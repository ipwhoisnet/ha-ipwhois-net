# IPWHOIS.net for Home Assistant

Shows the public IP address of your home, your internet provider and where the internet thinks you are. It also warns you when your address lands on the IPWHOIS.net blacklist.

## What you get

One device, *Internet connection*, with these entities:

| Entity | Example |
|---|---|
| Public IP | `203.0.113.25` |
| Provider | `Example Telecom` |
| ASN | `AS64500` |
| Country | `Croatia` |
| City | `Zagreb` |
| Network type (off by default) | `isp` |
| Blacklisted | on when your IP is on the blacklist |
| VPN or proxy | on when the address belongs to a VPN, proxy or Tor exit |

Ideas for automations: get a phone notification when your public IP changes, when it gets blacklisted (mail from your server will then bounce), or when your VPN drops and you are back on your own provider.

## Install

With [HACS](https://hacs.xyz): *HACS*, three dots, *Custom repositories*, add `https://github.com/ipwhoisnet/ha-ipwhois-net` as *Integration*. Then search for IPWHOIS.net, install, and restart Home Assistant.

By hand: copy `custom_components/ipwhois_net` into your `config/custom_components/` folder and restart.

Then: *Settings, Devices & services, Add integration, IPWHOIS.net*.

## Settings

* **API key**: optional. The integration makes 2 requests per check, so the default hourly check uses 48 of the 200 free daily lookups. A free key from [ipwhois.net/account/api](https://ipwhois.net/account/api) gives 1,000.
* **Check every**: 60 minutes by default, at least 15.

## Privacy

The integration sends nothing about your home except what any website sees: your public IP address, when it asks ipwhois.net for it. Details: [privacy policy](https://ipwhois.net/privacy-policy).

## License

MIT
