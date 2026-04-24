# Yara1 – Smart Mobile Shop Management System

## Features
- **Dashboard** – Sales revenue, profit, repair income, counts – ek nazar mein
- **Purchases** – Mobile aur accessories ki khareed ka record (brand, model, IMEI, supplier, cost)
- **Sales** – Har sale ka record with customer info, IMEI, payment mode
- **Repairs** – Hardware / software repair jobs (IMEI, Chipset, Tools used, Technician, Status tracking)

## How to Run

```bash
cd yara1
pip install -r requirements.txt
python main.py
```

## Database
SQLite file `yara1_shop.db` automatically ban jaati hai pehli baar run karne par.

## Repair Status Colors
| Status      | Color   |
|-------------|---------|
| Pending     | Yellow  |
| In Progress | Blue    |
| Success     | Green   |
| Failed      | Red     |
| Delivered   | Purple  |
