# Outlook Repeatedly Prompting for Password
When Microsoft 365 Outlook keeps asking for credentials:
1. Close Outlook completely.
2. Open Credential Manager -> Windows Credentials and remove all entries starting with `MicrosoftOffice16_Data` or `Outlook`.
3. Reopen Outlook and sign in with the user's MFA prompt. If it still loops, check Entra ID sign-in logs for Conditional Access blocks.