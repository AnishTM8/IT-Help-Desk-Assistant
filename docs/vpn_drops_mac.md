# VPN Keeps Disconnecting on macOS
If a user's VPN drops every 10-15 minutes on a Mac:
1. Open System Settings -> Network -> VPN and disable "Disconnect on Idle".
2. Flush the DNS cache by running `sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`.
3. If using GlobalProtect or WireGuard, update the client to the latest version and verify the user's Wi-Fi isn't switching between 2.4GHz and 5GHz.