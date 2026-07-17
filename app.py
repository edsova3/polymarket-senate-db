from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import func

from config import Config
from models import db, Race, Trade, Outcome

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)


@app.route("/")
def home():
    races = Race.query.order_by(Race.RaceID).all()
    return render_template("index.html", races=races)


@app.route("/trades")
def trades():
    query = Trade.query

    race_id = request.args.get("race_id")
    buy_or_sell = request.args.get("buy_or_sell")

    if race_id:
        query = query.filter(Trade.RaceID == int(race_id))
    if buy_or_sell:
        query = query.filter(Trade.BuyOrSell == buy_or_sell)

    trade_list = query.order_by(Trade.StockTradeTime.desc()).limit(200).all()
    all_races = Race.query.order_by(Race.RaceID).all()

    return render_template(
        "trades.html",
        trades=trade_list,
        all_races=all_races,
        selected_race_id=race_id,
        selected_bs=buy_or_sell,
    )


@app.route("/trades/add", methods=["GET", "POST"])
def add_trade():
    all_races = Race.query.order_by(Race.RaceID).all()

    if request.method == "POST":
        new_trade = Trade(
            RaceID=int(request.form["race_id"]),
            StockTradeTime=datetime.fromisoformat(request.form["stock_trade_time"]),
            AccountID=request.form["account_id"],
            BuyOrSell=request.form["buy_or_sell"],
            PartyBeingTraded=request.form["party_being_traded"],
            NetDirection=request.form["net_direction"],
            Amount=request.form["amount"],
            Shares=int(request.form["shares"]),
            Price=request.form["price"],
        )
        db.session.add(new_trade)
        db.session.commit()
        flash(f"Trade #{new_trade.TradeID} added.")
        return redirect(url_for("trades"))

    return render_template("add_trade.html", all_races=all_races)


@app.route("/trades/<int:trade_id>/edit", methods=["GET", "POST"])
def edit_trade(trade_id):
    trade = Trade.query.get_or_404(trade_id)
    all_races = Race.query.order_by(Race.RaceID).all()

    if request.method == "POST":
        trade.RaceID = int(request.form["race_id"])
        trade.StockTradeTime = datetime.fromisoformat(request.form["stock_trade_time"])
        trade.AccountID = request.form["account_id"]
        trade.BuyOrSell = request.form["buy_or_sell"]
        trade.PartyBeingTraded = request.form["party_being_traded"]
        trade.NetDirection = request.form["net_direction"]
        trade.Amount = request.form["amount"]
        trade.Shares = int(request.form["shares"])
        trade.Price = request.form["price"]
        db.session.commit()
        flash(f"Trade #{trade.TradeID} updated.")
        return redirect(url_for("trades"))

    return render_template("edit_trade.html", trade=trade, all_races=all_races)


@app.route("/trades/<int:trade_id>/delete")
def delete_trade(trade_id):
    trade = Trade.query.get_or_404(trade_id)
    db.session.delete(trade)
    db.session.commit()
    flash(f"Trade #{trade_id} deleted.")
    return redirect(url_for("trades"))


@app.route("/analytics")
def analytics():
    # Mirrors the NetDirection GROUP BY queries from Milestone 2,
    # run per-race instead of with a single hardcoded RaceID.
    races = Race.query.order_by(Race.RaceID).all()

    labels, d_counts, r_counts, results = [], [], [], []

    for race in races:
        d_count = (
            db.session.query(func.count(Trade.TradeID))
            .filter(Trade.RaceID == race.RaceID, Trade.NetDirection == "D")
            .scalar()
        ) or 0
        r_count = (
            db.session.query(func.count(Trade.TradeID))
            .filter(Trade.RaceID == race.RaceID, Trade.NetDirection == "R")
            .scalar()
        ) or 0

        total = d_count + r_count
        pct_d = round((d_count / total) * 100, 2) if total else 0

        labels.append(f"{race.State} ({race.RaceID})")
        d_counts.append(d_count)
        r_counts.append(r_count)
        results.append({
            "race_id": race.RaceID,
            "state": race.State,
            "d_count": d_count,
            "r_count": r_count,
            "pct_d": pct_d,
        })

    return render_template(
        "analytics.html",
        results=results,
        labels=labels,
        d_counts=d_counts,
        r_counts=r_counts,
    )


if __name__ == "__main__":
    app.run(debug=True)
