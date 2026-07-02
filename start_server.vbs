Set objShell = CreateObject("WScript.Shell")

' Start Django server hidden (0 = hidden window)
objShell.Run "cmd /c cd /d D:\ntn_consultancy_mis && venv\Scripts\python manage.py runserver", 0, False

' Wait 2 seconds for server to start
WScript.Sleep 2000

' Open browser
objShell.Run "http://127.0.0.1:8000/", 1, False
