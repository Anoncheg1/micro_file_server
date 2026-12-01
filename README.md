![build](https://github.com/Anoncheg1/micro_file_server/workflows/release-linux-packages/badge.svg)
![build](https://github.com/Anoncheg1/micro_file_server/workflows/Tests/badge.svg)

# Table of Contents

1.  [Description](#orgd1e733e)
2.  [Features:](#org58f5941)
3.  [Dependencies](#orgb5d14b0)
4.  [Installation](#installation)
5.  [Usage](#org0fa2131)
6.  [Default settings](#orgb47cec6)
7.  [Screenshot](#orgb47cec7)
8.  [Note](#orgb47cec5)
9.  [Donate](#donate)


# Description

Serve current dir over HTTP/HTTPS (up/download). Allow simple and customizable HTTP/HTTPS file sharing between systems.

HTTP and HTTPS server that allow to download and upload files.

Micro autoindex and file hosting server with one Flask framework dependence in single file.

Gunicorn is supported.

<a id="org58f5941"></a>

# Features:

Allow to transfer files between systems easily and safely.

-   ftp-like design.
-   ability to upload file and hide hidden files
-   protection from folder escaping and injecting.
-   size calculation.
-   flexible configuration with enironmental variables.
-   optional basic file type recognition: text, image, audio, video
-   easy viewing text files by mime type faking.
-   hiding files and directories that starts with '.' dot character.
-   HTTPS/TLS/SSL supported with cert and key files or with dynamic "adhoc" key.
-   all in a single `micro_file_server/__main__.py` file.
-   run as production ready ginicorn or a simple python HTTP server.
-   Support for NixOS, Guix, Debian, Ubuntu and Gentoo.

<a id="org58f5941"></a>

# Dependencies

Python version >= 3.10

Flask >= 2.3.2 ``` pip install flask ```

cryptography >= 41.0.4 ``` pip install cryptography ``` optionally required for TLS --cert

Lower version may work as well.

<a id="installation"></a>

# Installation

```bash
BASE="https://github.com/Anoncheg1/micro_file_server/releases/download/v1.0.1"

# Debian / Ubuntu (amd64)
wget "$BASE/micro-file-server_1.0.1_amd64.deb" "$BASE/micro-file-server_1.0.1_amd64.deb.sha256"
printf '%s  %s\n' "$(awk '{print $1}' micro-file-server_1.0.1_amd64.deb.sha256)" micro-file-server_1.0.1_amd64.deb | sha256sum -c -
sudo apt install ./micro-file-server_1.0.1_amd64.deb
micro-file-server --help

# NixOS / Nix
nix --extra-experimental-features 'nix-command flakes' profile install github:Anoncheg1/micro_file_server/v1.0.1#micro-file-server
micro-file-server --help

# NixOS Proxmox LXC image
wget "$BASE/nixos-system-x86_64-linux.tar.xz"
sha256sum nixos-system-x86_64-linux.tar.xz

# Guix package/profile install (native Guix approach)
SOURCE="https://github.com/Anoncheg1/micro_file_server/archive/refs/tags/v1.0.1.tar.gz"
wget -O v1.0.1.tar.gz "$SOURCE"
HASH="$(guix hash v1.0.1.tar.gz)"
tar -xzf v1.0.1.tar.gz
cd micro_file_server-1.0.1
sed -i "s#REPLACE_WITH_52_CHAR_NIX_BASE32_HASH#$HASH#" packaging/guix/micro-file-server.scm
guix install -f packaging/guix/micro-file-server.scm
micro-file-server --help

# Guix relocatable archive (no Guix package/profile management)
cd ..
wget "$BASE/micro-file-server-1.0.1-guix.tar.xz" "$BASE/micro-file-server-1.0.1-guix.tar.xz.sha256"
printf '%s  %s\n' "$(awk '{print $1}' micro-file-server-1.0.1-guix.tar.xz.sha256)" micro-file-server-1.0.1-guix.tar.xz | sha256sum -c -
mkdir -p micro-file-server-guix
tar -xJf micro-file-server-1.0.1-guix.tar.xz -C micro-file-server-guix
./micro-file-server-guix/bin/micro-file-server --help

# Gentoo
eselect repository enable anonch
emaint sync -r anonch
FEATURES=test USE=gunicorn emerge --ask --verbose --tree app-misc/micro-file-server --autounmask=y

# Any system
git clone --depth=1 https://github.com/Anoncheg1/micro_file_server
cd micro_file_server
PYTHONPATH=. python3 packaging/guix/wrapper.py
```

<a id="org0fa2131"></a>

# Usage

    cd downloads
    python micro_file_server/__main__.py --cert=.cert/cert.pem --key=.cert/key.pem

or

    python -m micro_file_server --host 0.0.0.0 --port 8080
or

    python micro_file_server/__main__.py --port 8081

To disable uploads:

    python -m micro_file_server --noupload

or
    export FLASK_RUN_HOST=0.0.0.0 FLASK_RUN_PORT=8082
    export FLASK_BASE_DIR='/tmp'
    python -m micro_file_server



Built-in development web server is secure enough, but you may install production Web server: ``` pip install gunicorn ```

    gunicorn micro_file_server.__main__:app --bind 0.0.0.0:8080

or for HTTPS:

    export FLASK_UPLOADING_ENABLED=True
    gunicorn micro_file_server.__main__:app --bind 0.0.0.0:8080 --certfile=.cert/cert.pem --keyfile=.cert/key.pem

<a id="orgb47cec6"></a>

# Defaults, that you can change:

    export FLASK_FILENAME_MAX_LENGTH=40
    export FLASK_MIMETYPE_RECOGNITION=True
    export FLASK_SMALL_TEXT_DO_NOT_DOWNLOAD=True
    export FLASK_SMALL_TEXT_ENCODING="utf-8"
    export FLASK_UPLOADING_ENABLED=True
    export FLASK_HIDE_HIDDEN=False
    export FLASK_ALLOW_REWRITE=True

<a id="orgb47cec7"></a>

# Create self signied TLS

```bash
mkdir -p .cert
SANS="IP:127.0.0.1,IP:192.168.1.101"
SANS=$(ip -color=never -o -4 addr show | awk '{print $4}' | cut -d/ -f1 | sed 's/^/IP:/' | paste -sd,)
openssl req -x509 -newkey rsa:4096 -sha256 -nodes \
  -keyout .cert/key.pem \
  -out .cert/cert.pem \
  -days 365 \
  -subj "/CN=localhost" \
  -addext "subjectAltName=$SANS"
```

# Screenshot

![](https://github.com/Anoncheg1/micro_file_server/raw/main/Screenshot.png)

<a id="orgb47cec5"></a>

# Note

Current dirrectory become network-exposed, run only in an isolated, unprivileged dir, without no secrets/creds.

<a id="donate"></a>

## Donate

You may sponsor the author directly with cryptocurrencies

- BTC (Bitcoin) address: 1CcDWSQ2vgqv5LxZuWaHGW52B9fkT5io25

![BTC](https://raw.githubusercontent.com/Anoncheg1/public-share/refs/heads/main/BTC-1CcDWSQ2vgqv5LxZuWaHGW52B9fkT5io25.png)

- USDT (Tether TRX-TRON) address: TVoXfYMkVYLnQZV3mGZ6GvmumuBfGsZzsN

![BTC](https://raw.githubusercontent.com/Anoncheg1/public-share/refs/heads/main/USDT-TVoXfYMkVYLnQZV3mGZ6GvmumuBfGsZzsN.png)

- TON (Telegram) address: UQC8rjJFCHQkfdp7KmCkTZCb5dGzLFYe2TzsiZpfsnyTFt9D

# Keywords

Filesharing, fileserver, httpserver, microhttp, simplehttp.
