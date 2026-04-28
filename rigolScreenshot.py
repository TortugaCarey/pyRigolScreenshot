#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""This is a Python application intended to capture screenshots
   from network connected Rigol oscilloscopes"""

__author__ = "Carey Sonsino"
__copyright__ = "Copyright 2026, Tortuga Carey"
__license__ = "MIT"
__version__ = "1.0.0"
__status__ = "Prototype"


import binascii
import datetime
import netifaces
import tkinter
import tkinter as tk
import vxi11

from tkinter import ttk, Event, filedialog
from vxi11.vxi11 import Instrument, InterfaceDevice, Vxi11Exception


class RigolScreenshot(object):
    """
    This class displays a GUI to capture screenshots from a
    network connected Rigol Oscilloscope
    """
    DEFAULT_SCREEN_SCALE = 1
    # DEFAULT_SCREEN_SCALE must be an integer value
    assert DEFAULT_SCREEN_SCALE == int(DEFAULT_SCREEN_SCALE)
    SCREEN_IMAGE_W = 800
    SCREEN_IMAGE_H = 480
    # SCREEN_IMAGE_FORMAT = "JPEG"
    SCREEN_IMAGE_FORMAT = "PNG"

    def __init__(self):
        """
        Initialize an instance of a RigolScreenshot object
        """
        self._vxi11_devices = []
        self._rigol_instruments = []
        self._instr = None

        self._current_screen_scale = RigolScreenshot.DEFAULT_SCREEN_SCALE
        self._current_image_data = None

        # tkinter widgets
        self._tk_search_button = None
        self._tk_grab_button = None
        self._tk_device_list = None
        self._tk_image_panel = None
        self._tk_status_label = None
        self._tk_menu = None
        self._tk = tk.Tk(screenName=None, baseName=None, className="Tk", useTk=True)
        self.build_ui(self._tk)

        # Search for devices after the main loop starts
        self._tk.after(ms=10, func=self.search_for_devices)

        self._tk.mainloop()

    def _set_screen_scale(self, scale: int = 1) -> None:
        """
        Set the scale of the GUI
        :param scale: Integer scale (defaults to 1)
        :return: None
        """
        self._current_screen_scale = int(scale)

        w = RigolScreenshot.SCREEN_IMAGE_W * self._current_screen_scale
        h = (RigolScreenshot.SCREEN_IMAGE_H + 84) * self._current_screen_scale
        self._tk.geometry(str(int(w)) + "x" + str(int(h)))

        if self._current_image_data is not None:
            self.display_image(self._current_image_data)

        self._tk.update()

    def _enable_ui(self, enable: bool = True) -> None:
        """
        Enable the widgets in the GUI
        :param enable: True to enable the user interface widgets, false to disable
        :return: None
        """
        # buttons use tk.NORMAL/tk.DISABLED
        tk_state = tk.DISABLED if not enable else tk.NORMAL
        self._tk_search_button["state"] = tk_state
        self._tk_grab_button["state"] = tk_state
        # combobox uses "readonly"/tk.DISABLED
        self._tk_device_list["state"] = "readonly" if enable else tk_state
        # menu uses entryconfig(n, tk.NORMAL/tk.DISABLED)
        for i in range(1, len(self._tk_menu.children)):
            self._tk_menu.entryconfig(i, state=tk_state)
        self._tk.update()

    def _update_status(self, status: str = "") -> None:
        """
        Update the text of the status GUI field
        :param status: String to display
        :return: None
        """
        if self._tk_status_label is not None:
            # Note: if the window is closed while trying to update the
            # status label it will raise a tkinter.TclError
            try:
                self._tk_status_label["text"] = status
                # force a refresh
                self._tk.update()
            except tkinter.TclError:
                pass

    def search_for_devices(self) -> list[str]:
        """Perform a network scan for Rigol devices
        :return: List of strings representing the devices that were found
        """
        self._rigol_instruments = []
        self._update_status("Searching for Rigol instruments...")
        try:
            self._enable_ui(False)

            # Note: vxi11.list_devices() does not scan all interfaces
            # self._vxi11_devices = vxi11.list_devices()
            self._vxi11_devices = []
            # List of "gateway IP addresses" for each interface
            # A "gateway IP address" is the .255 address for the specific interface IP
            # For example, if the interface IP address is 192.168.1.100,
            # the gateway IP is 192.168.1.255
            gw_ips = []
            for iface in netifaces.interfaces():
                addrs = netifaces.ifaddresses(iface)
                if addrs.get(netifaces.AF_INET) is not None:
                    inet_addr = addrs[netifaces.AF_INET]
                    if inet_addr and len(inet_addr) > 0:
                        ip = inet_addr[0].get('addr')
                        ip_parts = ip.split('.')
                        ip_parts[3] = '255'
                        gw_ips.append('.'.join(ip_parts))
            self._vxi11_devices.extend(vxi11.list_devices(ip=gw_ips))
            self._rigol_instruments = self.list_rigols(ip=gw_ips)

            if self._tk_device_list is not None:
                vals = []
                for d in self._rigol_instruments:
                    vals.append(d[1])
                self._tk_device_list['values'] = vals
                index = 0
                if len(self._rigol_instruments) > index:
                    self._tk_device_list.current(newindex=index)
                    self.select_rigol(self._rigol_instruments[index])
                else:
                    # search has completed with no results
                    self._update_status()
        finally:
            self._enable_ui(True)

        return self._rigol_instruments

    @property
    def rigols(self) -> list[str]:
        """
        List of discovered Rigol devices
        :return: List of strings
        """
        return self._rigol_instruments

    def select_rigol(self, rigol: str) -> None:
        """
        Select a device
        :param rigol: String representing the device to select
        :return: None
        """
        self._instr = vxi11.Instrument(rigol[0])
        self._update_status("Selected Rigol: " + rigol[1])

    def display_image(self, img_bytes: bytes) -> None:
        """
        Display the specified image
        :param img_bytes: Bytes representing the image to display
        :return: None
        """
        if self._tk_image_panel is not None:
            photo_img = tk.PhotoImage(name=None, data=img_bytes).zoom(
                int(self._current_screen_scale))
            self._tk_image_panel.configure(image=photo_img)
            self._tk_image_panel.image = photo_img
            self._tk_image_panel["text"] = (
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

            # successfully loaded image, clear the status
            self._update_status("")

    def _clear_current_image(self) -> None:
        """
        Clear the image shown in the GUI
        :return: None
        """
        self._current_image_data = None
        if self._tk_image_panel and hasattr(self._tk_image_panel, "image"):
            self._tk_image_panel.configure(image="")
            self._tk_image_panel.image.blank()
            self._tk_image_panel.image = None
            self._tk_image_panel["text"] = ""
            # force a refresh
            self._tk.update()

    def save_current_image_as(self) -> None:
        """
        Display a dialog to choose the destination file for the captured image
        :return: None
        """
        if self._current_image_data is None:
            self._update_status("Error: No image to save")
        else:
            new_file = tk.filedialog.asksaveasfile(title="Save Image As...",
                                                   filetypes=(
                                                       (RigolScreenshot.SCREEN_IMAGE_FORMAT + " Image",
                                                        "*." + RigolScreenshot.SCREEN_IMAGE_FORMAT.lower()),
                                                       ),
                                                   defaultextension="." + RigolScreenshot.SCREEN_IMAGE_FORMAT.lower(),
                                                   confirmoverwrite=True,
                                                   mode="wb")
            if new_file is not None:
                try:
                    new_file.write(self._current_image_data)
                    self._update_status("Image saved")
                except IOError as e:
                    new_file.close()
                    self._update_status("Error saving image: " + str(e))

    def grab(self) -> None:
        """
        Capture an image from the selected Rigol device
        :return: None
        """
        try:
            self._enable_ui(False)

            # if there is an existing image, clear it
            self._clear_current_image()
            if self._instr is not None:
                self._update_status("Retrieving Rigol screen image...")
                data = None
                try:
                    self._instr.open()
                    # by default, the instrument is getting a max_recv_size of 1500
                    # but this results in very slow transfers
                    # increase the data transfer rate to receive the image faster
                    self._instr.max_recv_size = 1024 * 1024
                    # data = self._instr.ask_raw(":DISPlay:DATA?")
                    self._instr.write(":DISPlay:DATA? ON,OFF," + RigolScreenshot.SCREEN_IMAGE_FORMAT.upper())
                    # default BMP24
                    # self._instr.write(":DISPlay:DATA?")

                    # start = datetime.datetime.now()

                    data = self._instr.read_raw()

                    # stop = datetime.datetime.now()
                    # timediff = stop - start
                    # print("Image RX time: " + str(timediff))

                except Vxi11Exception as e:
                    self._update_status("Error retrieving image: " + str(e))
                finally:
                    self._instr.close()

                if data is not None:
                    # Note: The data starts with a TMC header (something like this: #9000077800)
                    #       "#" is the start character
                    #       "9" is the number of following characters representing the data length
                    #       "nnn..." is the data length (the next "9" characters- "000077800")
                    tmc_header_len = RigolScreenshot.tmc_header_bytes(data)
                    # Note: The data contains a terminating '\n' character that should be removed
                    img_data = data[tmc_header_len:-1]

                    # with open("out-raw." + RigolScreenshot.SCREEN_IMAGE_FORMAT.lower(), mode="wb") as raw_out:
                    #     raw_out.write(img_data)

                    self._current_image_data = RigolScreenshot._correct_png_crcs(img_data)

                    try:
                        self.display_image(self._current_image_data)
                        self._update_status("")
                    except (ValueError, tkinter.TclError) as e:
                        self._update_status("Error loading image: " + str(e))
        finally:
            self._enable_ui(True)

    # first TMC byte is "#"
    # second is '0' through '9', and tells how many of the next ASCII chars
    # should be converted to an integer.
    # The integer will be the length of the data stream (in bytes)
    # after all the data bytes, the last char is '\n'
    @staticmethod
    def tmc_header_bytes(data: bytes) -> int:
        """
        Get the length (number of bytes) of the specified data
        :param data: Data stream bytes
        :return: Integer length
        """
        return 2 + int(bytes.decode(data[1:2], 'utf-8'))

    @staticmethod
    def _correct_png_crcs(png_bytes: bytes) -> bytes:
        """
        Fix the CRC of the specified PNG image
        :param png_bytes: Bytes representing the PNG image
        :return: PNG bytes with the CRC corrected
        """
        # Need to fix the tEXt chunk CRCs. WTF Rigol?
        # find tEXt (0x74455874)
        # the 4 bytes before the match is the length (-4 for the "tEXt" type)
        # the 4 bytes after the match is the (incorrect) CRC
        # once we hit IDAT (0x49444154) we know that we're (probably) done

        # create a mutable copy of the bytes
        png_ba = bytearray(png_bytes)
        ix = png_ba.find('tEXt'.encode('utf-8'), 0)
        while ix >= 0:
            len_bytes = png_ba[ix - 4:ix]
            data_len = int.from_bytes(len_bytes, byteorder="big", signed=False)
            crc_bytes = png_ba[ix:ix + data_len + 4]
            crc = binascii.crc32(crc_bytes)
            fixed_crc_bytes = crc.to_bytes(4, byteorder="big")
            crc_index = ix + data_len + 4
            png_ba[crc_index: crc_index + 4] = fixed_crc_bytes

            # look for the next matching index
            ix = png_ba.find('tEXt'.encode('utf-8'), ix + 1)

        # return the corrected png bytes
        return bytes(png_ba)

    @staticmethod
    def list_rigols(ip: list[str] = None, timeout: int = 1) -> list[str]:
        """List resource strings for all detected VXI-11 devices
        :param ip: Device IP address, or None to scan all IP addresses
        :param timeout: Timeout in seconds
        :return: List of resource strings
        """
        res = []

        for host in vxi11.list_devices(ip, timeout):
            instr = None
            try:
                # try connecting as an instrument
                instr = Instrument(host)
                instr.open()
                idn = instr.ask("*IDN?")
                if "RIGOL" in idn.upper():
                    res.append(("TCPIP::%s::INSTR" % host, idn))
            except Vxi11Exception:
                # try:
                #     # try connecting as a GPIB interface
                #     intf_dev = InterfaceDevice(host)
                #     # enumerate connected devices
                #     devs = intf_dev.find_listeners()
                #     res.extend(['TCPIP::%s::gpib0,%d::INSTR' % (host, d) for d in devs])
                # except Vxi11Exception:
                #     # if that fails, just list the host
                #     res.append("TCPIP::%s::INSTR" % host)
                pass
            finally:
                instr.close()

        return res

    # NOTE: This is provided in the latest upstream python-vxi11 master, but not in the latest release package
    @staticmethod
    def list_resources(ip: str = None, timeout: int = 1) -> list[str]:
        """List resource strings for all detected VXI-11 devices
        :param ip: Device IP address, or None to scan all IP addresses
        :param timeout: Timeout in seconds
        :return: List of resource strings
        """
        res = list[str]()

        for host in vxi11.list_devices(ip, timeout):
            try:
                # try connecting as an instrument
                instr = Instrument(host)
                instr.open()
                res.append("TCPIP::%s::INSTR" % host)
            except Vxi11Exception:
                try:
                    # try connecting as a GPIB interface
                    intf_dev = InterfaceDevice(host)
                    # enumerate connected devices
                    devs = intf_dev.find_listeners()
                    res.extend(['TCPIP::%s::gpib0,%d::INSTR' % (host, d) for d in devs])
                except Vxi11Exception:
                    # if that fails, just list the host
                    res.append("TCPIP::%s::INSTR" % host)
        return res

    def device_select(self, tk_event: Event) -> None:
        """
        Perform a device selection in response to a GUI action
        :param tk_event: Event indicating the device to select
        :return: None
        """
        vals = self._tk_device_list['values']
        if tk_event.x < len(vals):
            self.select_rigol(self._rigol_instruments[tk_event.x])

    def build_ui(self, tk_window: tkinter.Tk) -> None:
        """
        Build the GUI
        :param tk_window: Toplevel widget / main window
        :return: None
        """
        tk_window.title("RigolScreenshot")
        self._set_screen_scale(scale=RigolScreenshot.DEFAULT_SCREEN_SCALE)
        tk_window.resizable(False, False)
        # tk_window.geometry("1000x880")
        # tk_window.resizable(True, True)

        # search button
        tk_window.columnconfigure(0, weight=0)
        # device combobox
        tk_window.columnconfigure(1, weight=3)
        # grab button
        tk_window.columnconfigure(2, weight=0)

        # buttons
        tk_window.rowconfigure(0, weight=0)
        # image
        tk_window.rowconfigure(1, weight=3)
        # status
        tk_window.rowconfigure(2, weight=0)

        self._tk_search_button = tk.Button(tk_window, text="Search",
                                           command=self.search_for_devices)
        self._tk_search_button.grid(column=0, row=0, sticky=tk.W)

        self._tk_device_list = ttk.Combobox(tk_window, state="readonly")
        self._tk_device_list.grid(column=1, row=0, sticky=tk.EW)
        self._tk_device_list.bind("<<ComboboxSelected>>", self.device_select)

        self._tk_grab_button = tk.Button(tk_window, text="Grab", command=self.grab)
        self._tk_grab_button.grid(column=2, row=0, sticky=tk.E)

        self._tk_image_panel = ttk.Label(tk_window, text="", compound="top")
        # self._tk_image_panel["background"] = "red"
        self._tk_image_panel.grid(column=0, row=1, columnspan=3, sticky=tk.NSEW)

        self._tk_status_label = ttk.Label(tk_window, text="[status]", borderwidth=2, relief="sunken")
        # self._tk_status_label["background"] = "yellow"
        self._tk_status_label.grid(column=0, row=2, columnspan=3, sticky=tk.EW)

        # Menu
        self._tk_menu = tk.Menu(tk_window)

        file = tk.Menu(self._tk_menu, tearoff=False)
        file.add_command(label="Save as...", command=self.save_current_image_as)
        file.add_separator()
        file.add_command(label="Exit", command=self._tk.quit)
        self._tk_menu.add_cascade(label="File", menu=file)

        view = tk.Menu(self._tk_menu, tearoff=False)
        zoom = tk.Menu(self._tk_menu, tearoff=False)
        for z in range(1, 5):
            zoom.add_command(label=str(z),
                             command=lambda menu_zoom_value=z: self._set_screen_scale(menu_zoom_value))
        view.add_cascade(label="Zoom", menu=zoom)
        self._tk_menu.add_cascade(label="View", menu=view)

        tk_window.config(menu=self._tk_menu)


if __name__ == '__main__':
    # Create the GUI
    _rm = RigolScreenshot()
