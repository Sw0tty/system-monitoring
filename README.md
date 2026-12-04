<h1 align="center">
  <!-- <img src="./src/icons/logo/128.png" alt="Логотип" width="64" height="64" align="absmiddle"> -->
  Systems Monitoring
</h1>

### Built With

![Python][Python-url]
![Node][Node-url]
[![Angular][Angular.io]][Angular-url]
![Vite][Vite-url]
![TypeScript][TypeScript-url]

## Getting started

1. Clone the repo
   ```sh
   git clone https://github.com/Sw0tty/system-monitoring.git
   ```
2. Install Python 3.15.2
3. Build backend
   ```sh
   cd ./server_core/
   python.exe -m venv venv
   ./venv/Scripts/activate
   pip install -r .\requirements.txt
   playwright install
   ```
4. Build frontend
   ```sh
   cd ./server_ui/
   npm install
   ```
5. Run system
   ```sh
   python.exe run.py
   ```

## Project Description

### ServerCore
Responsible for maintaining the storage of systems and their logs. Performing work on configured actions in the created systems, as well as transmitting information to the bot with the necessary settings.

### ServerUI
A visual shell for configuring system monitoring, executing scripts and configuring them, as well as for tracking all system life cycles.

### TeleBot
During setup, it is in the background and waits for a command from the server to send messages in Telegram. Or commands from the user to receive information from the server and reply to the chat.



[Python-url]: https://img.shields.io/badge/Python-3.15.2-555555?style=for-the-badge&logo=python&logoColor=F1BE26&labelColor=4486BC
[Angular.io]: https://img.shields.io/badge/Angular-DD0031?style=for-the-badge&logo=angular&logoColor=white
[Angular-url]: https://angular.io/
[Vite-url]: https://img.shields.io/badge/Vite-8678FD?style=for-the-badge&logo=vite&logoColor=FFCE26
[TypeScript-url]: https://img.shields.io/badge/TypeScript-3179C7?style=for-the-badge&logo=typescript&logoColor=FFFFFF
[Node-url]: https://img.shields.io/badge/Node-26.14.0-555555?style=for-the-badge&logo=node.js&logoColor=5FA04E&labelColor=ffffff
