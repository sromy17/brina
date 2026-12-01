"""Run this at home to see what your network can actually find,
before you change any config:

    pip install -r requirements-real.txt
    python scripts/discover.py

It checks Sonos (SoCo multicast) and Kasa (LAN broadcast) and prints
your Hue bridge if you set HUE_BRIDGE_IP in .env. If this finds
nothing, the FastAPI app won't either -- usually it means the machine
is not on the same Wi-Fi/VLAN as the devices, or a VPN is in the way.
"""
import asyncio
import os


def check_sonos():
    try:
        import soco
        speakers = list(soco.discover() or [])
        print(f"Sonos: {len(speakers)} found")
        for s in speakers:
            print(f"  - {s.player_name}  ip={s.ip_address}  uid={s.uid}")
    except ImportError:
        print("Sonos: soco not installed (pip install -r requirements-real.txt)")
    except Exception as e:
        print(f"Sonos: error: {e}")


async def check_kasa():
    try:
        from kasa import Discover
        found = await Discover.discover()
        print(f"Kasa: {len(found)} found")
        for ip, dev in found.items():
            print(f"  - {getattr(dev, 'alias', '?')}  ip={ip}")
    except ImportError:
        print("Kasa: python-kasa not installed (pip install -r requirements-real.txt)")
    except Exception as e:
        print(f"Kasa: error: {e}")


def check_hue():
    ip = os.getenv("HUE_BRIDGE_IP", "")
    print(f"Hue: bridge IP {'set (' + ip + ')' if ip else 'not set in .env -- find it in the Hue app'}")


if __name__ == "__main__":
    check_sonos()
    asyncio.run(check_kasa())
    check_hue()
