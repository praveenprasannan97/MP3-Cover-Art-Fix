# MP3-Cover-Art-Fix
Fix Cover Art of MP3 files for Fiio Snowsky Echo, Echo Mini &amp; Echo Disk

This python script batch converts cover arts of mp3 into 640*640 pixels jpg for Fiio Snowsky Echo / Echo Mini / Echo disk and copy them into Converted_mp3 folder without modifing original files.

## For Windows

### Install Python3

Download Python from https://www.python.org/ OR Install Python 3.14 using Winget:

Open PowerShell or Command Prompt as Administrator and run:

```powershell
winget install Python.Python.3.14
```
  
### Install Packages
  
Install required packages:
  
```powershell
pip install mutagen Pillow
```

### Copy MP3_Cover_Art_Fix.py file with MP3 files
  
Place the "MP3_Cover_Art_Fix.py" script in the folder containing the MP3 files you want to convert. You can organise mp3 files into subfolders, it will be replicted in Converted folder.
  
Example:
```text
Audio Files
│
├── Audio1.mp3
├── Audio2.mp3
├── Audio3.mp3
├── Sub Folder
|   ├── Audio4.mp3
|   └── Audio5.mp3
└── MP3_Cover_Art_Fix.py
```
  
### Run the converter
  
***Simply double-click:***
  
MP3_Cover_Art_Fix.py
  
or ***open Command Prompt in the folder and run:***
  
```cmd
python MP3_Cover_Art_Fix.py
```

The script will automatically process every ".mp3" file in the current folder and the sub folders. if the file already exist in Converted_mp3 folder, it will be skipped without converting again

## For Linux
  
### Install Python
  
### Ubuntu/Debian
  
```bash
sudo apt update
sudo apt install python3
```
### Fedora
  
```bash
sudo dnf install python3
```
  
### Arch Linux
  
```bash
sudo pacman -S python
```

### Install Packages
  
Install required packages:
  
```bash
pip install mutagen Pillow
```
  
### Download the project
  
Clone the repository or download it as a ZIP and extract it.
  
```bash
git clone https://github.com/praveenprasannan97/MP3-Cover-Art-Fix.git
```
  
### Copy .py file with MP3 files
  
Place the "MP3_Cover_Art_Fix.py" script in the folder containing the MP3 files you want to convert. You can organise mp3 files into subfolders, it will be replicted in Converted folder.
  
Example:
```text
Audio Files
│
├── Audio1.mp3
├── Audio2.mp3
├── Audio3.mp3
├── Sub Folder
|   ├── Audio4.mp3
|   └── Audio5.mp3
└── MP3_Cover_Art_Fix.py
```

  
### Run the converter
  
***open Terminal in the folder and run:***
  
```bash
python3 MP3_Cover_Art_Fix.py
```
  
The script will automatically process every ".mp3" file in the current folder and the sub folders. if the file already exist in Converted_mp3 folder, it will be skipped without converting again

## License
  
This project is released under the AGPL-3.0 License. Feel free to modify and distribute it.