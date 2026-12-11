@echo off
REM Double-click this on the laptop (laptop must be on RoverAP).
REM Copies the new dashboard + survey program + autostart script to the Pi,
REM puts them in place and turns on autostart. Type the Pi password when asked
REM (up to 3 times: copy, login, sudo).
set P=C:\Users\Admin\Documents\SCHOOL\SEM 5 PROJECT
echo === 1/2 Copying files to the Pi ===
scp "%P%\pi_gate2_controller\gate2_pi.py" "%P%\pi_gate2_controller\dashboard.html" "%P%\pi_zero2w_integration\setup\04_autostart_current.sh" nukkilw@10.42.0.1:
if errorlevel 1 goto fail
echo === 2/2 Installing on the Pi ===
ssh -t nukkilw@10.42.0.1 "mv ~/gate2_pi.py ~/dashboard.html ~/pi_gate2_controller/ && sudo bash ~/04_autostart_current.sh"
if errorlevel 1 goto fail
echo.
echo All done. Open http://10.42.0.1:8080/dash
pause
exit /b 0
:fail
echo.
echo Something failed. Take a screenshot of this window and send it.
pause
