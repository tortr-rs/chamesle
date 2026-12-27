<p align="center"><img src="artwork/banner.png" alt="Chamesle" width="480"></p>

*Pronounced /tʃa.mes.le/.*

# Chamesle

A small DIY Linux distribution, on musl or glibc, made by one person. It boots to a text login and you build up
from there. It is not a beginner distribution.

- **mag**, the package manager: one C file, signed repositories, and it reads other distributions' packages
- **rifle**, the coreutils: one C file
- **OpenRC** for init, **mksh** for the shell (bash on glibc), **limine** to boot
- old and new hardware: from a Pentium 4 with 256 MB to a 2023 laptop

## musl or glibc

| | musl | glibc |
| --- | --- | --- |
| for | the default | NVIDIA's driver, Steam, programs built only for glibc |
| packages | about 28,000 | Artix's and Arch's, about 25,000, and the AUR built on your machine |
| machines | x86-64 and 32-bit x86 | x86-64 |

Packages are binary. `mag build` can also build from a CRUX, Void or Exherbo source tree.

## Get it

[chamesle.org](https://chamesle.org) has the downloads, the handbook and the news. Write the ISO to a stick,
boot it and run `chamesle-install`, or install by hand with the handbook.

## The code

| repository | what |
| --- | --- |
| [tortr-rs/system](https://github.com/tortr-rs/system) | the system around mag and rifle: handbook, tools, ISO, kernel |
| [tortr-rs/mag](https://github.com/tortr-rs/mag) | the package manager |
| [tortr-rs/rifle](https://github.com/tortr-rs/rifle) | the coreutils |
| this one | the website, in `docs/` |

The rest of this repository is what built Chamesle 0.7 and earlier, the Void based distribution. It is not how
Chamesle is built today.

## Helping out

Try it, break it, [open an issue](https://github.com/tortr-rs/system/issues).

## Name and logo

The code is free to use, change and share under its license. The Chamesle name, the layered C logo and Taupi stand
for the Chamesle Project: please give your own version its own name and logo.
