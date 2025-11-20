' Silent launcher for OBS Hotkey Daemon - v2.0
' Runs in background without console window

Set objShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' Get the directory where this script is located
strScriptPath = objFSO.GetParentFolderName(WScript.ScriptFullName)
strDaemonPath = objFSO.BuildPath(strScriptPath, "hotkey_daemon.py")

' Change to the script directory
objShell.CurrentDirectory = strScriptPath

' Try multiple Python executables in order of preference
Dim pythonExe
pythonExe = ""

' Method 1: Try pythonw.exe (silent, no console)
pythonExe = FindPython("pythonw.exe")

' Method 2: Fallback to python.exe if pythonw not found
If pythonExe = "" Then
    pythonExe = FindPython("python.exe")
End If

' Method 3: Try py launcher with -w flag (Windows Python Launcher)
If pythonExe = "" Then
    pythonExe = FindPython("py.exe")
    If pythonExe <> "" Then
        pythonExe = pythonExe & " -w"
    End If
End If

' Launch daemon if we found Python
If pythonExe <> "" Then
    ' Run in hidden mode (0 = hidden window, False = don't wait)
    objShell.Run """" & pythonExe & """ """ & strDaemonPath & """", 0, False
Else
    ' Failed to find Python - show error
    MsgBox "Error: Could not find Python installation." & vbCrLf & vbCrLf & _
           "Please ensure Python is installed and added to PATH.", _
           vbCritical, "OBS Hotkey Daemon"
End If

Set objShell = Nothing
Set objFSO = Nothing

' Helper function to find Python executable
Function FindPython(exeName)
    Dim objExec, strOutput
    On Error Resume Next

    ' Try to find executable using WHERE command
    Set objExec = objShell.Exec("where " & exeName)

    ' Wait briefly for result
    Dim timeout
    timeout = 0
    Do While objExec.Status = 0 And timeout < 20
        WScript.Sleep 50
        timeout = timeout + 1
    Loop

    ' Read output
    If Not objExec.StdOut.AtEndOfStream Then
        strOutput = Trim(objExec.StdOut.ReadLine())
        If objFSO.FileExists(strOutput) Then
            FindPython = strOutput
            Exit Function
        End If
    End If

    FindPython = ""
    On Error GoTo 0
End Function
