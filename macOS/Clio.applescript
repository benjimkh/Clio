on run
	set builtRoot to "__CLIO_ROOT__"
	set launchLog to builtRoot & "/data/audit/launch.log"
	set launcher to builtRoot & "/scripts/launch_clio.sh"
	set homePath to POSIX path of (path to home folder)

	display notification "Opening Filmnet vault…" with title "Clio"

	try
		do shell script "mkdir -p " & quoted form of (builtRoot & "/data/audit")
		do shell script "echo $(date -u +%Y-%m-%dT%H:%M:%SZ) app double-click root=" & quoted form of builtRoot & " >> " & quoted form of launchLog
		set shellCmd to "export HOME=" & quoted form of homePath & "; " & ¬
			"export CLIO_GUI=1; " & ¬
			"export PATH=" & quoted form of ("/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH") & "; " & ¬
			"cd " & quoted form of builtRoot & " && " & ¬
			"/bin/bash " & quoted form of launcher & " --app >> " & quoted form of launchLog & " 2>&1"
		do shell script shellCmd
	on error errMsg number errNum
		display alert "Clio" message ("Vault baz nashod." & return & return & errMsg & return & return & "Log: " & launchLog) as critical
	end try
end run
