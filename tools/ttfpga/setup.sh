#!/bin/bash -ex

mkdir tt_fpga
cd tt_fpga

wget -N https://github.com/YosysHQ/oss-cad-suite-build/releases/download/2026-12-13/oss-cad-suite-linux-x64-20261213.tgz

tar xvf oss-cad-suite-linux-x64-20261213.tgz

source oss-cad-suite/environment
# update pip to get rid of the message that you should update pip
tabbypy3 -m pip install --upgrade pip

git clone https://github.com/TinyTapeout/tt-support-tools.git tt
cd tt

# pip -r requirements.txt throws:
# ERROR: pip's dependency resolver does not currently take into account all the packages that are installed. This behaviour is the source of the following dependency conflicts.
#apycula 0.37.dev24+g924a00aff requires fastcrc, which is not installed.
# apycula 0.37.dev24+g924a00aff requires msgspec, which is not installed.

# So do this first:
pip3 install numpy==1.26.4 msgspec fastcrc

pip3 install -r requirements.txt

