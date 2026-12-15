# Vanmam-on-AI LinkedIn Job Assistant

This Windows desktop helper searches LinkedIn Easy Apply listings for configured roles, displays job details, and can request an optional AI fit summary. You must review each listing and complete/submit every application yourself in Chrome. The assistant does not submit applications.

## Requirements

- Windows
- Python 3.10 or later
- Google Chrome
- A LinkedIn account

## First-time setup

1. Extract the project and open the inner `vanmam-on-ai-linkedin-jobapply-bot-main` folder.
2. Double-click `first_run.bat`. It installs the packages and opens the local setup page.
3. Enter your LinkedIn username, password, target roles, and optionally a resume path. Supported resume formats are `.txt`, `.pdf`, and `.docx`.
4. Optionally add Telegram details for notifications and remote End/Restart commands.
5. To use AI matching, enter a Gemini API key and tick the consent box. The resume text, job descriptions, and optional experience/profile links will be sent to Google Gemini only when this box is checked. Leave it unchecked to keep that text on your computer.

The LinkedIn password, Gemini key, and Telegram token are stored using the Windows credential store. Other settings and logs are stored under `%LOCALAPPDATA%\VanmamOnAI`; they are not written into the project folder.

## Run again

Double-click `run.bat`. The assistant opens Chrome and asks you to finish any login verification in the browser. Keep the command window open: it is used for review prompts and Telegram control.

For each listing, the assistant prints the available details and optional AI fit summary. You choose whether to open Easy Apply. Complete and review the form in Chrome, then record whether you submitted it. Do not rely on the assistant to answer application questions.

The assistant checks up to 25 listings per configured role in one run. Separate multiple roles with commas.

## Troubleshooting

- Check `%LOCALAPPDATA%\VanmamOnAI\logs\vanmam.log` for errors.
- If Chrome or LinkedIn changes its page layout, the assistant may no longer locate listings or Easy Apply buttons. Update the selectors in `job_apply.py` after verifying the current page structure.
- If dependencies fail to install, install a supported Python version and rerun `first_run.bat`.
- Keep your credentials, API key, Telegram bot token, and resume private. Do not upload them to a public repository or share them in screenshots.
- If an older version created `user_config.txt`, remove that legacy file after confirming you no longer need its plaintext settings.

AI matching is optional and requires a Gemini API key; API usage may be subject to Google's terms and quotas. Telegram commands are accepted only from the configured chat ID.
