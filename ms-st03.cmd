@echo off
setlocal
cd /d "%~dp0"
if not exist "vendor-probe.sh" (
 echo Extract both files from the ZIP before running.
 pause
 exit /b 1
)
where adb.exe >nul 2>&1
if errorlevel 1 (
 echo Put both files in the Android SDK platform-tools folder next to adb.exe.
 pause
 exit /b 1
)
echo Connect only MS-ST03 with USB debugging authorized.
adb.exe get-state || goto failed
adb.exe shell sh < "vendor-probe.sh" > "ms-st03.txt" 2>&1
findstr /B /C:"ro.vendor.build.version.sdk=" /C:"ro.vndk.version=" "ms-st03.txt" || goto failed
echo Report saved in "%CD%\ms-st03.txt"
pause
exit /b 0
:failed
echo Check adb devices and USB debugging authorization.
pause
exit /b 1
