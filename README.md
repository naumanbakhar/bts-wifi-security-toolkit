# BTS Wi-Fi Security Toolkit

![BTS Wi-Fi Security Toolkit — Python, PyQt5, Linux](docs/images/bts-wifi-security-banner.jpg)

A Linux desktop application for authorized wireless security assessments and educational lab environments, built with Python and PyQt5. The application is branded as **Black Turbans of Salam — WiFi Security Toolkit**, version 2.0.

## Overview

BTS Wi-Fi Security Toolkit brings wireless interface management, network discovery, capture-file review and structured reporting into a single desktop interface. It provides a dark-themed workspace with live network tables, log output and dedicated viewers for assessment data.

The source also includes active wireless testing and credential-audit functions. These are intended only for isolated systems and networks the operator owns or has explicit authorization to assess. Active testing can disrupt connectivity.

## Features

- **Desktop interface:** PyQt5 widgets, module launcher, splash screen and welcome dialog.
- **Network visibility:** Displays wireless network identifiers, channels, encryption information and signal observations.
- **Capture review:** Dedicated CSV and capture-result viewers, with an optional Wireshark integration.
- **Reporting:** Access-point and station views, raw CSV display and save/copy controls.
- **Process management:** Background execution handling, a real-time log and stop controls.
- **Environment checks:** Linux dependency and wireless-interface checks.

## Technology stack

| Component | Technology |
| --- | --- |
| Language | Python 3 |
| Desktop framework | PyQt5 / Qt |
| Platform | Linux |
| Data formats | CSV and packet-capture files |
| Integrations | Aircrack-ng suite, Linux wireless utilities; optional Wireshark |

## Interface previews

The screenshots below were rendered from the supplied PyQt5 UI source with synthetic lab data. No live network scan or security test was performed.

### Main desktop workspace

![Main toolkit dashboard in offline preview mode](docs/images/toolkit-dashboard.png)

### Network monitor and logs

![Network monitoring table containing synthetic lab records](docs/images/network-monitor.png)

### CSV review

![CSV viewer with synthetic access point records](docs/images/csv-viewer.png)

## Responsible use

Use this project only for lawful, authorized assessments in controlled environments. Do not use it against third-party networks without the owner's explicit permission. Review the source and applicable software licenses before distributing, and keep sensitive captures, credentials and private logs out of the repository.

## Project status

The desktop interface has been rendered off-screen for these previews. Hardware compatibility, live wireless operations and end-to-end behavior have not been independently verified. This is a desktop application, not a hosted web service.
