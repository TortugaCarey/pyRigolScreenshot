# RigolScreenshot

RigolScreenshot is a Python GUI application intended to capture screenshots from network connected Rigol oscilloscopes.

## Dependencies

(all Python)

* `netifaces` (used to enumerate PC network interfaces and IP addresses)
* `python-vxi11` (used to perform network device discovery and control to capture the device display contents)
* `tkinter` (used to create and display the GUI)

## Compatibility

As this application is pure Python, it _should_ work in Linux, Mac OS, and Windows*.

*I do not play the Windows license game so I have never run it there.

## Usage

After cloning this project, the recommended usage is to create and activate a python virtual environment, install the dependencies, then run the application.

First time:
```
cd pyRigolScreenshot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python rigolScreenshot.py
```

After the virtual environment is set up and the dependencies are installed, any time a new terminal is opened it's just:
```
cd pyRigolScreenshot
source .venv/bin/activate
python rigolScreenshot.py
```

When the application starts, it will automatically begin searching for devices on the network. A search can also be initiate using the `Search` button.

<p align='center'><img src='https://github.com/TortugaCarey/pyRigolScreenshot-assets/blob/main/RigolScreenshot_searching.png' alt='Searching for Device'></p>

After the device search completes, the drop-down box next to the `Search` button will be populated with the discovered device(s). If a single device is discovered, it will be selected automatically. If multiple devices are discovered, use the drop-down box to select the desired device.

<p align='center'><img src='https://github.com/TortugaCarey/pyRigolScreenshot-assets/blob/main/RigolScreenshot_selected.png' alt='Device Selected'/></p>

After a device is selected, use the `Grab` button to capture the current screen from the device. The screenshot will be displayed in the large center area of the application.

<p align='center'><img src='https://github.com/TortugaCarey/pyRigolScreenshot-assets/blob/main/RigolScreenshot_grab.png' alt='Grab'/></p>

The screenshot can be saved as a PNG image using the `File->Save as...` menu option.

The `View->Zoom` menu option can be used to change the display size of the GUI (mostly useful for high-resolution monitors where the application appears very small).

