@echo off
chcp 65001 >nul
cd /d "%~dp0"
call mvn -q test-compile
if errorlevel 1 exit /b 1
java -Dstdout.encoding=UTF-8 -cp "target/classes;target/test-classes" edu.course.campus.checks.BaselineChecks
