<p align="center"><img src="artwork/banner.png" alt="Chamesle" width="480"></p>

*Pronounced /tʃa.mes.le/.*

# Chamesle: runs anything.

Chamesle is a free, complete operating system for PCs, with its own kernel, C library, system utils, system management,
boot loader, installer and desktop. Programs of FreeBSD, Linux, OpenBSD, NetBSD, DragonFly and Windows run on it side by side.

[![Carbine, the desktop](docs/img/carbine.jpg)](https://chamesle.org/desktop.html)

*Carbine: the future we were promised.*

**Chamesle 1 “New Year”** is out: [download it](https://chamesle.org/download.html), write it to a USB stick, and start the computer from it.

## The parts

| | |
| --- | --- |
| [noel](https://github.com/tortr-rs/noel) | the kernel, the installer, and the scripts that make the release |
| [c](https://github.com/tortr-rs/c) | the C library, one file |
| [rifle](https://github.com/tortr-rs/rifle) | the system utils, one C file: shell, everyday commands, make, doas, network |
| [mag](https://github.com/tortr-rs/mag) | the system management, one C file: packages, services, the init, the boot loader |
| [carbine](https://github.com/tortr-rs/carbine) | the desktop |
| [con](https://github.com/tortr-rs/con) | a console on the bare screen |
| [xgip](https://github.com/tortr-rs/xgip) | Xbox One and Series pads over USB |

All of it is on [git.chamesle.org](https://git.chamesle.org) too.

## This repository

`docs/` is the website, [chamesle.org](https://chamesle.org), with the [handbook](https://chamesle.org/handbook.html) and the
package repository. The rest is the Linux distribution Chamesle was until r36: `build.sh`, `editions/`, `overlay/` and `tools/`
made its images.

## Name and logo

The code is free to use, change and share under its license. The Chamesle name, the layered C logo and Taupi
stand for the Chamesle Project: please give your own version its own name and logo.
