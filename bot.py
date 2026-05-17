#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv
from dataclasses import dataclass

@dataclass
class BotConfig:
    base_stake: float = 10.0
    payout: float = 0.82
    loss_multiplier: float = 3.0
    max_chain: int = 4
    max_session_loss: float = 200.0
    max_stake: float = 200.0

class Bot:
    def __init__(self, cfg: BotConfig):
        self.cfg=cfg; self.balance=0.0; self.stake=cfg.base_stake; self.chain=0
        self.equity=[0.0]
    def signal(self, closes):
        if len(closes)<3:return 0
        m=closes[-1]-closes[-3]
        return 1 if m>0 else (-1 if m<0 else 0)
    def update(self, won):
        if won:
            self.balance += self.stake*self.cfg.payout; self.stake=self.cfg.base_stake; self.chain=0
        else:
            self.balance -= self.stake; self.chain+=1
            if self.chain>=self.cfg.max_chain: self.stake=self.cfg.base_stake; self.chain=0
            else: self.stake=min(self.stake*self.cfg.loss_multiplier,self.cfg.max_stake)
        self.equity.append(self.balance)
    def stop(self): return self.balance <= -abs(self.cfg.max_session_loss)

def load_rows(path):
    rows=[]
    with open(path,newline='') as f:
        for r in csv.DictReader(f):
            rows.append({'timestamp':r['timestamp'],'open':float(r['open']),'close':float(r['close'])})
    return rows

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data',required=True); ap.add_argument('--stake',type=float,default=10)
    ap.add_argument('--payout',type=float,default=0.82); ap.add_argument('--loss-multiplier',type=float,default=3)
    args=ap.parse_args()
    rows=load_rows(args.data)
    cfg=BotConfig(base_stake=args.stake,payout=args.payout,loss_multiplier=args.loss_multiplier)
    bot=Bot(cfg); trades=[]; closes=[]
    for i in range(len(rows)-1):
        if bot.stop(): break
        closes.append(rows[i]['close']); s=bot.signal(closes)
        if s==0: continue
        won = (rows[i+1]['close']>rows[i]['close']) if s==1 else (rows[i+1]['close']<rows[i]['close'])
        before=bot.stake; bot.update(won)
        trades.append({'timestamp':rows[i]['timestamp'],'signal':'CALL' if s==1 else 'PUT','won':won,'stake':before,'balance':round(bot.balance,4)})
    wins=sum(1 for t in trades if t['won'])
    peak=-10**9; max_dd=0.0
    for e in bot.equity:
        peak=max(peak,e); max_dd=max(max_dd,peak-e)
    print('=== Backtest Summary ===')
    print('trades:',len(trades)); print('wins:',wins); print('win_rate:', round((wins/len(trades)) if trades else 0.0,4))
    print('pnl:',round(bot.balance,4)); print('max_drawdown:',round(max_dd,4))
    if trades:
        with open('trades_output.csv','w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=trades[0].keys()); w.writeheader(); w.writerows(trades)
        print('Saved trades to trades_output.csv')

if __name__=='__main__': main()
