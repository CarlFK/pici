# pibup - pib upload form

import re
import shlex

from django.shortcuts import render

from django.views.decorators.csrf import csrf_protect, csrf_exempt

import paramiko

from .forms import UploadFileForm

LOAD_TIMEOUT = 120  # seconds; loading a 35T bitstream over JTAG takes a few seconds


def safe_name(name):
    """Keep only the base name and characters that need no shell quoting.

    Phones save a second download as 'top(1).bit'; brackets and spaces then
    break the openFPGALoader command line, so they become '_'.
    """
    name = name.replace("\\", "/").split("/")[-1]
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name).lstrip(".")
    return name or "upload.bit"


# @csrf_exempt
def pibup(request):

    pino=request.GET['pino']
    print(f"{pino=}")

    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file_name, output = handle_uploaded_file(
                    request.FILES["file"], pino, form.cleaned_data.get("load"))
            return render(request, "success.html",
                    {
                        "pino": pino,
                        "file_name": file_name,
                        "output": output,
                        })
    else:
        form = UploadFileForm()
    return render(request, "upload.html",
            {
                "pino": pino,
                "form": form,
                })

def handle_uploaded_file(f, pino, load=False):
    """Copy the upload to the Pi's Uploads/ dir; optionally load it onto the Arty.

    Returns (file name used on the Pi, openFPGALoader output or None).
    """

    o=100+int(pino)
    ip=f'10.21.0.{o}'

    # print(f"{o=}, {ip=}")

    client = paramiko.SSHClient()
    client.load_system_host_keys()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    # client.connect("ps1.fpgas.mithis.com", username='pi', port=10222)
    client.connect(ip, username='pi')
    try:
        sftp = client.open_sftp()

        file_name=safe_name(f.name)

        with sftp.open(f"Uploads/{file_name}", "wb+") as destination:
            for chunk in f.chunks():
                destination.write(chunk)
        sftp.close()

        output = None
        if load:
            if file_name.lower().endswith(".bit"):
                output = load_bitstream(client, file_name)
            else:
                output = "Not loaded: only .bit files can be loaded onto the FPGA."
        return file_name, output
    finally:
        client.close()

def load_bitstream(client, file_name):
    """Run openFPGALoader on the Pi (SRAM only, nothing is written to flash)."""
    cmd = f"openFPGALoader -b arty {shlex.quote('Uploads/' + file_name)} 2>&1"
    try:
        stdin, stdout, stderr = client.exec_command(cmd, timeout=LOAD_TIMEOUT)
        text = stdout.read().decode(errors="replace")
        status = stdout.channel.recv_exit_status()
    except Exception as e:  # timeout or lost connection
        return f"$ {cmd}\nfailed: {e}"
    # openFPGALoader redraws its progress bar with '\r'; keep only the last state of each line
    text = "\n".join(line.split("\r")[-1] for line in text.splitlines())
    return f"$ {cmd}\n{text}\n(exit status {status})"

def success(request):
    pino=request.GET['pino']
    return render(request, "success.html",
            {
                "pino": pino,
                })
