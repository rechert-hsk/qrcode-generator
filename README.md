# QR Code Generator (CLI)

Generate a PNG QR code from text/URL and embed a centered logo.

## Install

```bash
python3 -m pip install .
```

## Usage

```bash
qr-logo "https://example.com"
```

This writes `qrcode.png` using the bundled default logo.

### Common options

```bash
qr-logo "https://example.com" \
  --output out/my-qr.png \
  --logo imgs/logo.png \
  --size 1024 \
  --logo-scale 0.22
```

### Development install (editable)

```bash
python3 -m pip install -e .
```

## Help

```bash
qr-logo --help
```
