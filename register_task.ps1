$taskName = "DataBuddyAI Scanner"
$taskPath = "C:\Users\Lenovo\Desktop\DataBuddy-AI\run_scanner_restart.bat"

# Create scheduled task that runs at startup and at logon with highest privileges
schtasks /Create /TN "$taskName" /TR "\"$taskPath\"" /SC ONLOGON /RL HIGHEST /F
schtasks /Change /TN "$taskName" /RL HIGHEST
Write-Host "Scheduled task '$taskName' created or updated."

# Optional: register from XML (if you prefer the XML template), uncomment next line:
# Register-ScheduledTask -Xml (Get-Content -Path .\DataBuddyAI_ScheduledTask.xml -Raw) -TaskName $taskName
