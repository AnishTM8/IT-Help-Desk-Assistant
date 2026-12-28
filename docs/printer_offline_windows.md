# Network Printer Shows Offline on Windows
1. Ping the printer's static IP address from Command Prompt. If it fails, check the Ethernet cable or power-cycle the printer.
2. Open `services.msc`, right-click "Print Spooler", and click Restart.
3. In Printer Properties -> Ports, verify the port is set to Standard TCP/IP with the printer's IP (not a WSD port).