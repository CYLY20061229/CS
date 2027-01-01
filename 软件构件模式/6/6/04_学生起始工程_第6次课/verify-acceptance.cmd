@echo off
chcp 65001 >nul
cd /d "%~dp0"
call mvn -q compile
if errorlevel 1 exit /b 1
if not exist "target\acceptance-checks" mkdir "target\acceptance-checks"
if errorlevel 1 exit /b 1
javac -encoding UTF-8 -source 8 -target 8 -cp target/classes -d target/acceptance-checks acceptance/CoreChecks.java
if errorlevel 1 exit /b 1
java -Dstdout.encoding=UTF-8 -cp "target/classes;target/acceptance-checks" edu.course.campus.checks.CoreChecks
