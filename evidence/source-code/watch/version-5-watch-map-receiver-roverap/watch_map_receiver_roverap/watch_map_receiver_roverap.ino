#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <esp_heap_caps.h>
#include <Arduino_GFX_Library.h>
#include <Arduino_DriveBus_Library.h>
#include <memory>
#include "pin_config.h"

// Prototype for the Waveshare ESP32-S3-Touch-AMOLED-2.06.
// The watch receives/display images; it does not run mapping or gas inference.
//
// RX3 "RoverAP" version (copy of watch_map_receiver RX2, 2026-12-11):
// the watch joins the Pi hotspot by itself at power-on with a FIXED address,
// so the Pi can always send the finished map to http://10.42.0.6 .
// >>> Put your hotspot password below (the one used with 02_hotspot.sh). <<<
#define ROVER_SSID "RoverAP"
#define ROVER_PASS "PUT_HOTSPOT_PASSWORD_HERE"
// Fixed address on the Pi hotspot (outside NetworkManager's .10+ DHCP pool).
const IPAddress WATCH_IP(10, 42, 0, 6);
const IPAddress PI_GATEWAY(10, 42, 0, 1);
const IPAddress SUBNET(255, 255, 255, 0);
namespace {
constexpr uint16_t MAX_W = 320;
constexpr uint16_t MAX_H = 250;
constexpr size_t MAX_PACKET = 8 + size_t(MAX_W) * MAX_H * 2;
constexpr uint8_t IMAGE_SLOTS = 4;
constexpr char AP_NAME[] = "WatchMapSetup";
// Centered 320x412 safe viewport; the 45-pixel perimeter stays black.
constexpr int16_t SAFE_X = 45;
constexpr int16_t SAFE_Y = 45;
constexpr int16_t SAFE_W = 320;
constexpr int16_t SAFE_H = 412;
constexpr int16_t SAFE_RIGHT = SAFE_X + SAFE_W;
constexpr int16_t SAFE_BOTTOM = SAFE_Y + SAFE_H;
constexpr size_t SAFE_PIXELS = size_t(SAFE_W) * SAFE_H;
constexpr size_t TOTAL_PIXELS = size_t(LCD_WIDTH) * LCD_HEIGHT;
constexpr size_t RING_PIXELS = TOTAL_PIXELS - SAFE_PIXELS;
static_assert(SAFE_PIXELS == 131840, "Unexpected safe viewport pixel count");
static_assert(TOTAL_PIXELS == 205820, "Unexpected display pixel count");
static_assert(RING_PIXELS == 73980, "Unexpected outer ring pixel count");
constexpr int16_t HEADER_X = SAFE_X + 8;
constexpr int16_t HEADER_Y = SAFE_Y + 8;
constexpr int16_t STATUS_Y = SAFE_Y + 36;
constexpr int16_t DIVIDER_Y = SAFE_Y + 66;
constexpr int16_t CONTENT_TOP = SAFE_Y + 78;
constexpr int16_t TAB_TOP = SAFE_BOTTOM - 48;
constexpr int16_t TAB_BOTTOM = SAFE_BOTTOM;
constexpr int16_t TAB_LABEL_Y = TAB_TOP + 12;

Arduino_DataBus *bus = new Arduino_ESP32QSPI(
    LCD_CS, LCD_SCLK, LCD_SDIO0, LCD_SDIO1, LCD_SDIO2, LCD_SDIO3);
Arduino_GFX *gfx = new Arduino_CO5300(
    bus, LCD_RESET, 0, LCD_WIDTH, LCD_HEIGHT, 22, 0, 0, 0);
std::shared_ptr<Arduino_IIC_DriveBus> i2c =
    std::make_shared<Arduino_HWIIC>(IIC_SDA, IIC_SCL, &Wire);
void touchInterrupt();
std::unique_ptr<Arduino_IIC> touch(new Arduino_FT3x68(
    i2c, FT3168_DEVICE_ADDRESS, DRIVEBUS_DEFAULT_VALUE, TP_INT, touchInterrupt));
WebServer web(80);
Preferences prefs;

uint8_t *images[IMAGE_SLOTS] = {};
size_t imageLengths[IMAGE_SLOTS] = {};
uint8_t imageCount = 0;
uint8_t selected = 0;
uint8_t nextSlot = 0;
uint8_t *incoming = nullptr;
size_t incomingLength = 0;
bool uploadError = false;
bool redraw = true;
bool touchReady = false;
bool connectPending = false;
String pendingSsid;
String pendingPassword;
String apPassword;
String lastStatus;
uint32_t lastTouch = 0;
uint32_t lastStatusCheck = 0;
uint32_t lastJoinAttempt = 0;
enum class Tab : uint8_t { Map, Info };
Tab tab = Tab::Map;

const char PAGE[] PROGMEM = R"HTML(
<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Watch map upload</title><style>
body{font:17px system-ui;background:#111827;color:white;max-width:530px;margin:20px auto;padding:0 16px}
button,a{font:inherit;color:white}button{background:#176dd7;border:0;border-radius:8px;padding:12px;margin:8px 0}
a{color:#76baff}input{font:inherit;margin:8px 0}img{max-width:100%;border:1px solid #777}
</style></head><body>
<h2>Send an image to the watch</h2>
<p>Choose a PNG, JPEG, or WebP. This page converts it to the watch format.</p>
<input id="file" type="file" accept="image/png,image/jpeg,image/webp"><br>
<button id="send">Upload and show</button><p id="status">Ready.</p>
<img id="preview" hidden><p><a href="/images">Choose an uploaded image</a> · <a href="/wifi">Join Pi Wi-Fi</a></p>
<script>
const file=document.getElementById('file'),status=document.getElementById('status');
document.getElementById('send').onclick=async()=>{
 if(!file.files.length){status.textContent='Choose an image first.';return;}
 try{
  status.textContent='Converting image...';
  const f=file.files[0];
  if(!['image/png','image/jpeg','image/webp'].includes(f.type))throw Error('Use PNG, JPEG, or WebP.');
  const bitmap=await createImageBitmap(f);
  const scale=Math.min(1,320/bitmap.width,250/bitmap.height);
  const w=Math.max(1,Math.floor(bitmap.width*scale)),h=Math.max(1,Math.floor(bitmap.height*scale));
  const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  ctx.fillStyle='#000';ctx.fillRect(0,0,w,h);ctx.drawImage(bitmap,0,0,w,h);bitmap.close();
  const rgba=ctx.getImageData(0,0,w,h).data;
  const buf=new ArrayBuffer(8+w*h*2),v=new DataView(buf),bytes=new Uint8Array(buf);
  bytes.set([87,73,77,71],0);v.setUint16(4,w,true);v.setUint16(6,h,true);
  for(let i=0;i<w*h;i++){
   const j=i*4,a=rgba[j+3]/255;
   const r=Math.round(rgba[j]*a),g=Math.round(rgba[j+1]*a),b=Math.round(rgba[j+2]*a);
   v.setUint16(8+i*2,((r>>3)<<11)|((g>>2)<<5)|(b>>3),true);
  }
  document.getElementById('preview').src=canvas.toDataURL('image/png');
  document.getElementById('preview').hidden=false;
  const form=new FormData();
  form.append('image',new Blob([buf],{type:'application/octet-stream'}),'map.wimg');
  status.textContent=`Uploading ${w} x ${h}...`;
  const res=await fetch('/upload',{method:'POST',body:form});
  const message=await res.text();if(!res.ok)throw Error(message);
  status.textContent=message;
 }catch(e){status.textContent='Upload failed: '+e.message;}
};
</script></body></html>
)HTML";

uint16_t le16(const uint8_t *p) {
  return uint16_t(p[0]) | (uint16_t(p[1]) << 8);
}

bool validImage(const uint8_t *p, size_t n) {
  if (!p || n < 8 || memcmp(p, "WIMG", 4) != 0) return false;
  const uint16_t w = le16(p + 4), h = le16(p + 6);
  return w > 0 && h > 0 && w <= MAX_W && h <= MAX_H &&
         n == 8 + size_t(w) * h * 2;
}

void touchInterrupt() { touch->IIC_Interrupt_Flag = true; }

void printAt(int16_t x, int16_t y, const String &s, uint16_t color = 0xffff,
             uint8_t size = 2) {
  gfx->setTextColor(color);
  gfx->setTextSize(size);
  gfx->setCursor(x, y);
  gfx->print(s);
}

String connectionStatus() {
  if (WiFi.status() == WL_CONNECTED)
    return "Pi IP: " + WiFi.localIP().toString();
  return "Joining " ROVER_SSID "...";
}

void onWifiEvent(WiFiEvent_t event, WiFiEventInfo_t info) {
  if (event == ARDUINO_EVENT_WIFI_STA_DISCONNECTED)
    Serial.printf("RoverAP refused/dropped, reason %d\n", info.wifi_sta_disconnected.reason);
  else if (event == ARDUINO_EVENT_WIFI_STA_CONNECTED)
    Serial.println("RoverAP associated (Wi-Fi link up)");
}

void joinRover() {
  // Print why the last try failed: 1 = RoverAP not found (Pi hotspot off / out of range),
  // 4 = connect failed (usually wrong password), 6 = disconnected, 7 = still trying.
  Serial.printf("Wi-Fi status before retry: %d\n", (int)WiFi.status());
  static bool scanned = false;
  int n = scanned ? 0 : WiFi.scanNetworks();
  bool seen = scanned;
  scanned = true;
  for (int i = 0; i < n; i++) if (WiFi.SSID(i) == ROVER_SSID) {
    seen = true;
    Serial.printf("RoverAP seen: RSSI %d dBm, channel %d\n", WiFi.RSSI(i), WiFi.channel(i));
  }
  if (!seen && n >= 0) Serial.println("RoverAP NOT seen in scan (is the Pi hotspot on?)");
  WiFi.scanDelete();
  lastJoinAttempt = millis();
  WiFi.disconnect();
  WiFi.config(WATCH_IP, PI_GATEWAY, SUBNET);
  WiFi.begin(ROVER_SSID, ROVER_PASS);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);
  Serial.println("Joining " ROVER_SSID " as 10.42.0.6");
}

void drawScreen() {
  gfx->fillScreen(0x0000);  // AMOLED black, no animation.
  // Large inset keeps the title clear of the rounded display corners.
  printAt(HEADER_X, HEADER_Y, tab == Tab::Map ? "MAP RX3" : "INFORMATION", 0x07ff, 2);
  printAt(HEADER_X, STATUS_Y, connectionStatus(), 0xffff, 2);
  gfx->drawFastHLine(SAFE_X, DIVIDER_Y, SAFE_W, 0x4208);
  if (tab == Tab::Map) {
    if (imageCount > 0 && validImage(images[selected], imageLengths[selected])) {
      const uint16_t w = le16(images[selected] + 4), h = le16(images[selected] + 6);
      gfx->draw16bitRGBBitmap(SAFE_X + (SAFE_W - w) / 2,
                              CONTENT_TOP + (TAB_TOP - CONTENT_TOP - 32 - h) / 2,
                              reinterpret_cast<uint16_t *>(images[selected] + 8), w, h);
      printAt(HEADER_X, TAB_TOP - 28, "Image " + String(selected + 1) + " / " + String(imageCount), 0xffff, 2);
      if (imageCount > 1) printAt(HEADER_X, TAB_TOP - 14, "Tap sides to select", 0xffff, 1);
    } else {
      printAt(HEADER_X, CONTENT_TOP, "Waiting for map", 0xffff, 2);
      printAt(HEADER_X, CONTENT_TOP + 32, "BACKUP WI-FI:", 0xffff, 2);
      printAt(HEADER_X, CONTENT_TOP + 60, AP_NAME, 0x07ff, 2);
      printAt(HEADER_X, CONTENT_TOP + 96, "PASSWORD:", 0xffff, 2);
      printAt(HEADER_X, CONTENT_TOP + 124, apPassword, 0x07ff, 2);
      printAt(HEADER_X, CONTENT_TOP + 160, "OPEN BROWSER:", 0xffff, 2);
      printAt(HEADER_X, CONTENT_TOP + 188, "192.168.4.1", 0x07ff, 2);
    }
  } else {
    printAt(HEADER_X, CONTENT_TOP, "Survey info", 0xffff, 2);
    printAt(HEADER_X, CONTENT_TOP + 30, "Coming later", 0x7bef, 2);
    printAt(HEADER_X, CONTENT_TOP + 62, "No sensor values yet", 0xffff, 2);
    printAt(HEADER_X, CONTENT_TOP + 98, "SETUP WI-FI:", 0xffff, 2);
    printAt(HEADER_X, CONTENT_TOP + 126, AP_NAME, 0x07ff, 2);
    printAt(HEADER_X, CONTENT_TOP + 162, "PASSWORD:", 0xffff, 2);
    printAt(HEADER_X, CONTENT_TOP + 190, apPassword, 0x07ff, 2);
    printAt(HEADER_X, CONTENT_TOP + 226, "BROWSER:", 0xffff, 2);
    printAt(HEADER_X, CONTENT_TOP + 254, "192.168.4.1/wifi", 0x07ff, 2);
  }
  gfx->drawFastHLine(SAFE_X, TAB_TOP, SAFE_W, 0x4208);
  gfx->fillRect(SAFE_X, TAB_TOP + 2, SAFE_W / 2, TAB_BOTTOM - TAB_TOP - 2,
                tab == Tab::Map ? 0x03ef : 0x2104);
  gfx->fillRect(SAFE_X + SAFE_W / 2, TAB_TOP + 2, SAFE_W / 2, TAB_BOTTOM - TAB_TOP - 2,
                tab == Tab::Info ? 0x03ef : 0x2104);
  printAt(SAFE_X + SAFE_W / 4 - 18, TAB_LABEL_Y, "MAP", 0xffff, 2);
  printAt(SAFE_X + (3 * SAFE_W) / 4 - 24, TAB_LABEL_Y, "INFO", 0xffff, 2);
  redraw = false;
}

void serviceTouch() {
  if (!touchReady || !touch->IIC_Interrupt_Flag || millis() - lastTouch < 180) return;
  touch->IIC_Interrupt_Flag = false;
  lastTouch = millis();
  const int x = touch->IIC_Read_Device_Value(
      touch->Arduino_IIC_Touch::Value_Information::TOUCH_COORDINATE_X);
  const int y = touch->IIC_Read_Device_Value(
      touch->Arduino_IIC_Touch::Value_Information::TOUCH_COORDINATE_Y);
  if (x < SAFE_X || x >= SAFE_RIGHT || y < SAFE_Y || y >= SAFE_BOTTOM) return;
  if (y >= TAB_TOP) {
    const Tab wanted = x < SAFE_X + SAFE_W / 2 ? Tab::Map : Tab::Info;
    if (wanted != tab) { tab = wanted; redraw = true; }
  } else if (tab == Tab::Map && y >= TAB_TOP - 44 && y < TAB_TOP && imageCount > 1) {
    if (x < SAFE_X + SAFE_W / 2) selected = (selected + imageCount - 1) % imageCount;
    else selected = (selected + 1) % imageCount;
    redraw = true;
  }
}

void uploadChunk() {
  HTTPUpload &part = web.upload();
  if (part.status == UPLOAD_FILE_START) {
    if (incoming) heap_caps_free(incoming);
    incoming = static_cast<uint8_t *>(
        heap_caps_malloc(MAX_PACKET, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT));
    incomingLength = 0;
    uploadError = incoming == nullptr;
  } else if (part.status == UPLOAD_FILE_WRITE && !uploadError) {
    if (part.currentSize > MAX_PACKET - incomingLength) {
      uploadError = true;
      return;
    }
    memcpy(incoming + incomingLength, part.buf, part.currentSize);
    incomingLength += part.currentSize;
  } else if (part.status == UPLOAD_FILE_ABORTED) {
    uploadError = true;
    if (incoming) { heap_caps_free(incoming); incoming = nullptr; }
  }
}

void uploadDone() {
  if (uploadError || !validImage(incoming, incomingLength)) {
    if (incoming) { heap_caps_free(incoming); incoming = nullptr; }
    web.send(400, "text/plain", "Invalid image or insufficient PSRAM.");
    return;
  }
  const uint8_t slot = nextSlot;
  if (images[slot]) heap_caps_free(images[slot]);
  images[slot] = incoming;
  imageLengths[slot] = incomingLength;
  incoming = nullptr;
  incomingLength = 0;
  if (imageCount < IMAGE_SLOTS) imageCount++;
  selected = slot;
  nextSlot = (slot + 1) % IMAGE_SLOTS;
  tab = Tab::Map;
  redraw = true;
  web.send(200, "text/plain", "Image received. Check the watch MAP tab.");
}

void showImages() {
  String html = "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                "<h2>Watch images</h2>";
  if (!imageCount) html += "<p>No images uploaded yet.</p>";
  for (uint8_t i = 0; i < imageCount; ++i)
    html += "<p><a href='/select?slot=" + String(i) + "'>Image " +
            String(i + 1) + "</a></p>";
  html += "<p>Images are kept in RAM and disappear when the watch restarts.</p>"
          "<p><a href='/'>Upload another image</a></p>";
  web.send(200, "text/html", html);
}

void selectImage() {
  const String arg = web.arg("slot");
  if (arg.length() != 1 || arg[0] < '0' || arg[0] > '3') {
    web.send(400, "text/plain", "Invalid image number.");
    return;
  }
  const uint8_t slot = arg[0] - '0';
  if (slot >= imageCount || !images[slot]) {
    web.send(404, "text/plain", "Image not found.");
    return;
  }
  selected = slot;
  tab = Tab::Map;
  redraw = true;
  web.send(200, "text/plain", "Image selected on watch.");
}

void showWifi() {
  web.send(200, "text/html",
      "<meta name='viewport' content='width=device-width,initial-scale=1'>"
      "<h2>Join the Raspberry Pi hotspot</h2>"
      "<p>Use the Pi's 2.4 GHz hotspot SSID and password. The watch remembers them."
      " Your phone and watch should then join the same Pi network.</p>"
      "<form method='post' action='/connect'>"
      "SSID <input name='ssid' maxlength='32' required><br>"
      "Password <input name='password' type='password' maxlength='63'><br>"
      "<button>Connect watch</button></form>"
      "<p><a href='/'>Image upload</a></p>");
}

void connectWifi() {
  const String ssid = web.arg("ssid");
  if (ssid.isEmpty() || ssid.length() > 32) {
    web.send(400, "text/plain", "Enter a valid SSID.");
    return;
  }
  pendingSsid = ssid;
  pendingPassword = web.arg("password");
  prefs.putString("ssid", pendingSsid);
  prefs.putString("pass", pendingPassword);
  connectPending = true;
  web.send(200, "text/plain", "Saved. Watch is joining Wi-Fi; read its IP on screen.");
}

void startSetupAp() {
  apPassword = prefs.getString("ap-pass", "");
  if (apPassword.length() < 8) {
    char generated[17];
    snprintf(generated, sizeof(generated), "%08lx%08lx",
             static_cast<unsigned long>(esp_random()),
             static_cast<unsigned long>(esp_random()));
    apPassword = generated;
    prefs.putString("ap-pass", apPassword);
  }
  Serial.println("Watch map receiver RX3 (RoverAP)");
  Serial.print("Setup Wi-Fi: ");
  Serial.println(AP_NAME);
  Serial.print("Setup password: ");
  Serial.println(apPassword);
  Serial.println("Upload page: http://192.168.4.1");
  WiFi.softAP(AP_NAME, apPassword.c_str(), 6);  // same channel as RoverAP
}
}  // namespace

void setup() {
  Serial.begin(115200);
  heap_caps_malloc_extmem_enable(16 * 1024);
  if (!gfx->begin()) {
    Serial.println("Display initialization failed.");
    while (true) delay(1000);
  }
  gfx->fillScreen(0x0000);
  Wire.begin(IIC_SDA, IIC_SCL);
  touchReady = touch->begin();
  if (!touchReady) Serial.println("Touch initialization failed.");
  prefs.begin("watch-map", false);
  WiFi.onEvent(onWifiEvent);
  WiFi.mode(WIFI_AP_STA);
  // Reason 2 (auth expired) fix: lower TX power. Full power on some ESP32-S3
  // boards distorts the signal so the Pi never answers the login frames.
  WiFi.setTxPower(WIFI_POWER_8_5dBm);
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  startSetupAp();          // backup: phone upload page stays on 192.168.4.1
  joinRover();             // main: join the Pi hotspot automatically

  web.on("/", HTTP_GET, [] { web.send_P(200, "text/html", PAGE); });
  web.on("/upload", HTTP_POST, uploadDone, uploadChunk);
  web.on("/images", HTTP_GET, showImages);
  web.on("/select", HTTP_GET, selectImage);
  web.on("/wifi", HTTP_GET, showWifi);
  web.on("/connect", HTTP_POST, connectWifi);
  web.begin();
  drawScreen();
}

void loop() {
  web.handleClient();
  serviceTouch();
  if (connectPending) {   // manual /wifi page still works if ever needed
    connectPending = false;
    WiFi.begin(pendingSsid.c_str(), pendingPassword.c_str());
    pendingPassword = "";
  }
  // Retry the Pi hotspot every 15 s until it is up (e.g. Pi booted after the watch).
  if (WiFi.status() != WL_CONNECTED && millis() - lastJoinAttempt > 20000) joinRover();
  if (millis() - lastStatusCheck > 1000) {
    lastStatusCheck = millis();
    const String now = connectionStatus();
    if (now != lastStatus) { lastStatus = now; redraw = true; }
  }
  if (redraw) drawScreen();
  delay(3);
}
