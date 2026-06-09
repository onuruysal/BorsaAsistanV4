"""
=============================================================
  BORSA GELİŞMİŞ AL-SAT TAHMİN MOTORU  v4.0
=============================================================
"""
import sys
import io
import warnings
import argparse

warnings.filterwarnings("ignore")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import matplotlib
matplotlib.use("Agg")

from utils import clean_old_cache, logger
from notifications import send_telegram
from outcome import update_outcome_db, load_outcome_db
from batch import run_batch, run_batch_notify
from analysis import run_full_analysis, run_live


def parse_args():
    parser = argparse.ArgumentParser(description="Borsa v4.0")
    parser.add_argument("ticker", nargs="?")
    parser.add_argument("--period", default="5y", choices=["3mo", "6mo", "1y", "2y", "5y", "10y"])
    parser.add_argument("--no-backtest", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--batch", type=str, nargs='?', const="DB", default="")
    parser.add_argument("--update-outcomes", action="store_true")
    parser.add_argument("--notify", action="store_true")
    parser.add_argument("--user-id", type=int, default=1)
    parser.add_argument("--test-telegram", action="store_true")
    parser.add_argument("--monitor", action="store_true", help="Real-time fiyat izleme")
    return parser.parse_args()


def main():
    args = parse_args()
    clean_old_cache()

    if args.test_telegram:
        send_telegram("✅ SuperBorsaBot bağlantısı başarılı!")
        print("Telegram mesajı gönderildi.")
        return

    if args.update_outcomes:
        logger.info("Outcome DB güncelleniyor...")
        update_outcome_db()
        db = load_outcome_db()
        stats = db.get("stats", {})
        if stats:
            print(f"✓ Outcome DB: {stats.get('total_signals', 0)} sinyal, WR: %{stats.get('win_rate', 0)}")
        else:
            print("✓ Outcome DB güncellendi (henüz yeterli veri yok)")
        return
        
    if args.monitor:
        from realtime import run_monitor
        run_monitor(interval_min=15)
        return

    if args.batch or args.notify:
        if args.notify:
            run_batch_notify(user_id=args.user_id, period=args.period, notify=True)
        else:
            run_batch(args.batch, args.period)
        return

    ticker = (args.ticker or input("  Hisse kodu: ").strip()).upper()

    if args.live:
        run_live(ticker, args.period)
        return

    run_full_analysis(ticker, args.period, args.no_backtest)


if __name__ == "__main__":
    main()