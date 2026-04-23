# Účtenková tiskárna

## USB udev práva

1. Připojit tiskárnu
2. Přes `dmesg` nebo `lsusb` získat `idVendor` a `idProduct` (pro Xprinter
   tiskárny to je `idVendor=1fc9, idProduct=2016`)
3. Nakopírovat udev rule [`99-escpos.rules`](99-escpos.rules) do
   `/etc/udev/rules.d/99-escpos.rules`
4. Reloadnout rules: `sudo udevadm control --reload-rules`
5. (Znovu) připojit tiskárnu
