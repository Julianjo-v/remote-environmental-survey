#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>

// Drive-only prototype for the existing two-motor ESP32 rover.
// Motor pins match the earlier sketch_oct31b wiring.
constexpr char AP_NAME[] = "ESP32-Robot-Test";
constexpr char AP_PASSWORD[] = "REPLACE_WITH_PRIVATE_PASSWORD";  // Set before flashing.
constexpr int RIGHT_IN1 = 26;
constexpr int RIGHT_IN2 = 27;
constexpr int LEFT_IN1 = 32;
constexpr int LEFT_IN2 = 33;
constexpr int RIGHT_MOTOR_POLARITY = -1;   // Both motors ran backward on Forward.
constexpr int LEFT_MOTOR_POLARITY = -1;
constexpr int DEFAULT_DRIVE_SPEED = 150;  // 0-255; start gently.
constexpr uint32_t COMMAND_TIMEOUT_MS = 400;

WebServer server(80);
bool moving = false;
bool serverReady = false;
uint32_t lastCommandMs = 0;

void setMotor(int in1, int in2, int speed) {
  speed = constrain(speed, -255, 255);
  if (speed >= 0) {
    ledcWrite(in2, 0);
    ledcWrite(in1, speed);
  } else {
    ledcWrite(in1, 0);
    ledcWrite(in2, -speed);
  }
}

void drive(int right, int left) {
  setMotor(RIGHT_IN1, RIGHT_IN2, right * RIGHT_MOTOR_POLARITY);
  setMotor(LEFT_IN1, LEFT_IN2, left * LEFT_MOTOR_POLARITY);
  moving = right != 0 || left != 0;
}

void stopRobot() { drive(0, 0); }

const char PAGE[] PROGMEM = R"HTML(
<!doctype html>
<html><head>
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>Rover drive</title>
<style>
body{font-family:Arial,sans-serif;background:#101820;color:white;text-align:center;margin:0;padding:24px}
.pad{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;max-width:360px;margin:30px auto}
button{height:80px;border:0;border-radius:14px;background:#2687d8;color:white;font-size:28px;touch-action:none}
button:active{background:#5eb4f4}#stop{background:#ca3333;font-size:20px}
small{color:#c7d0d8}
.speed{max-width:360px;margin:20px auto;text-align:left}
.speed label{display:block;margin-bottom:10px}
.speed input{width:100%;accent-color:#5eb4f4}
</style></head><body>
<h1>Rover control</h1>
<p>Hold a direction to drive. Release to stop.</p>
<div class="speed"><label for="speed">Speed: <strong id="speedValue">150</strong> / 255</label>
<input id="speed" type="range" min="0" max="255" step="5" value="150"></div>
<div class="pad">
  <span></span><button data-c="F">▲</button><span></span>
  <button data-c="L">◀</button><button id="stop">STOP</button><button data-c="R">▶</button>
  <span></span><button data-c="B">▼</button><span></span>
</div>
<small id="status">Connected to rover</small>
<script>
let timer=null;
const speedSlider=document.getElementById('speed');
speedSlider.addEventListener('input',()=>{
  document.getElementById('speedValue').textContent=speedSlider.value;
});
function send(c){fetch('/drive?cmd='+c+'&speed='+speedSlider.value,{cache:'no-store'}).catch(()=>{
  document.getElementById('status').textContent='Connection lost';
});}
function stop(){if(timer){clearInterval(timer);timer=null;}send('S');}
for(const button of document.querySelectorAll('[data-c]')){
  button.addEventListener('pointerdown',e=>{
    e.preventDefault();
    if(timer){clearInterval(timer);timer=null;}
    button.setPointerCapture(e.pointerId);
    send(button.dataset.c);
    timer=setInterval(()=>send(button.dataset.c),120);
  });
  button.addEventListener('pointerup',stop);
  button.addEventListener('pointercancel',stop);
  button.addEventListener('lostpointercapture',stop);
}
document.getElementById('stop').addEventListener('pointerdown',stop);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
window.addEventListener('blur',stop);
window.addEventListener('pagehide',stop);
document.addEventListener('contextmenu',e=>e.preventDefault());
</script></body></html>
)HTML";

void handleDrive() {
  const String command = server.arg("cmd");
  const int speed = server.hasArg("speed")
                        ? constrain(server.arg("speed").toInt(), 0, 255)
                        : DEFAULT_DRIVE_SPEED;
  lastCommandMs = millis();
  if (command == "F") drive(speed, speed);
  else if (command == "B") drive(-speed, -speed);
  else if (command == "L") drive(speed, -speed);
  else if (command == "R") drive(-speed, speed);
  else stopRobot();
  server.send(200, "text/plain", "OK");
}

void setup() {
  Serial.begin(115200);
  pinMode(RIGHT_IN1, OUTPUT);
  pinMode(RIGHT_IN2, OUTPUT);
  pinMode(LEFT_IN1, OUTPUT);
  pinMode(LEFT_IN2, OUTPUT);
  digitalWrite(RIGHT_IN1, LOW);
  digitalWrite(RIGHT_IN2, LOW);
  digitalWrite(LEFT_IN1, LOW);
  digitalWrite(LEFT_IN2, LOW);

  const bool pwmReady = ledcAttach(RIGHT_IN1, 20000, 8) &&
                        ledcAttach(RIGHT_IN2, 20000, 8) &&
                        ledcAttach(LEFT_IN1, 20000, 8) &&
                        ledcAttach(LEFT_IN2, 20000, 8);
  if (!pwmReady) {
    Serial.println("Motor PWM setup failed; rover will remain stopped.");
    return;
  }
  stopRobot();

  WiFi.mode(WIFI_AP);
  if (!WiFi.softAP(AP_NAME, AP_PASSWORD)) {
    Serial.println("Could not start the rover Wi-Fi hotspot.");
    return;
  }
  server.on("/", HTTP_GET, []() { server.send_P(200, "text/html", PAGE); });
  server.on("/drive", HTTP_GET, handleDrive);
  server.begin();
  serverReady = true;
  Serial.print("Connect phone to ");
  Serial.println(AP_NAME);
  Serial.print("Open http://");
  Serial.println(WiFi.softAPIP());
}

void loop() {
  if (serverReady) server.handleClient();
  if (moving && (millis() - lastCommandMs > COMMAND_TIMEOUT_MS ||
                 WiFi.softAPgetStationNum() == 0)) {
    stopRobot();
  }
  delay(2);
}
