from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import func

from config import Config
from models import db, Race, Trade, Outcome

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

def compute_net_direction(buy_sell, party):
    """
    Buy Democrat ('D') or Sell Republican ('R') -> net Democrat ('D')
    Buy Republican ('R') or Sell Democrat ('D') -> net Republican ('R')
    """
    if (buy_sell == "B" and party == "D") or (buy_sell == "S" and party == "R"):
        return "D"
    else:
        return "R"

@app.route("/")
def home():
    races = Race.query.order_by(Race.RaceID).all()
    return render_template("index.html", races=races)


@app.route("/trades")
def trades():
    query = Trade.query

    race_id = request.args.get("race_id")
    buy_or_sell = request.args.get("buy_or_sell")
    page = request.args.get("page", 1, type=int)
    per_page = 50

    if race_id:
        query = query.filter(Trade.RaceID == int(race_id))
    if buy_or_sell:
        query = query.filter(Trade.BuyOrSell == buy_or_sell)

    query = query.order_by(Trade.StockTradeTime.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    all_races = Race.query.order_by(Race.RaceID).all()

    return render_template(
        "trades.html",
        trades=pagination.items,
        pagination=pagination,
        all_races=all_races,
        selected_race_id=race_id,
        selected_bs=buy_or_sell,
    )


@app.route("/trades/add", methods=["GET", "POST"])
def add_trade():
    all_races = Race.query.order_by(Race.RaceID).all()

    if request.method == "POST":
        errors = []
        try:
            amount = float(request.form["amount"])
            if amount <= 0:
                errors.append("Amount must be greater than 0.")
        except (ValueError, KeyError):
            errors.append("Amount must be a valid number.")

        try:
            shares = int(request.form["shares"])
            if shares <= 0:
                errors.append("Shares must be a positive whole number.")
        except (ValueError, KeyError):
            errors.append("Shares must be a valid whole number.")

        try:
            price = float(request.form["price"])
            if price <= 0:
                errors.append("Price must be greater than 0.")
        except (ValueError, KeyError):
            errors.append("Price must be a valid number.")

        if not request.form.get("account_id", "").strip():
            errors.append("Account ID is required.")

        if not request.form.get("stock_trade_time"):
            errors.append("Trade time is required.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template(
                "add_trade.html", all_races=all_races, form_data=request.form
            )

        buy_or_sell = request.form["buy_or_sell"]
        party = request.form["party_being_traded"]

        new_trade = Trade(
            RaceID=int(request.form["race_id"]),
            StockTradeTime=datetime.fromisoformat(request.form["stock_trade_time"]),
            AccountID=request.form["account_id"].strip(),
            BuyOrSell=buy_or_sell,
            PartyBeingTraded=party,
            NetDirection=compute_net_direction(buy_or_sell, party),
            Amount=amount,
            Shares=shares,
            Price=price,
        )
        db.session.add(new_trade)
        db.session.commit()
        flash(f"Trade #{new_trade.TradeID} added.", "success")
        return redirect(url_for("trades"))

    return render_template("add_trade.html", all_races=all_races)


@app.route("/trades/<int:trade_id>/edit", methods=["GET", "POST"])
def edit_trade(trade_id):
    trade = Trade.query.get_or_404(trade_id)
    all_races = Race.query.order_by(Race.RaceID).all()

    if request.method == "POST":
        buy_or_sell = request.form["buy_or_sell"]
        party = request.form["party_being_traded"]

        trade.RaceID = int(request.form["race_id"])
        trade.StockTradeTime = datetime.fromisoformat(request.form["stock_trade_time"])
        trade.AccountID = request.form["account_id"]
        trade.BuyOrSell = buy_or_sell
        trade.PartyBeingTraded = party
        trade.NetDirection = compute_net_direction(buy_or_sell, party)
        trade.Amount = request.form["amount"]
        trade.Shares = int(request.form["shares"])
        trade.Price = request.form["price"]
        db.session.commit()
        flash(f"Trade #{trade.TradeID} updated.", "success")
        return redirect(url_for("trades"))

    return render_template("edit_trade.html", trade=trade, all_races=all_races)


@app.route("/trades/<int:trade_id>/delete")
def delete_trade(trade_id):
    trade = Trade.query.get_or_404(trade_id)
    db.session.delete(trade)
    db.session.commit()
    flash(f"Trade #{trade_id} deleted.", "success")
    return redirect(url_for("trades"))


@app.route("/analytics")
def analytics():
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

    buy_totals, sell_totals = [], []
    for race in races:
        buy_amt = (
            db.session.query(func.coalesce(func.sum(Trade.Amount), 0))
            .filter(Trade.RaceID == race.RaceID, Trade.BuyOrSell == "B")
            .scalar()
        )
        sell_amt = (
            db.session.query(func.coalesce(func.sum(Trade.Amount), 0))
            .filter(Trade.RaceID == race.RaceID, Trade.BuyOrSell == "S")
            .scalar()
        )
        buy_totals.append(round(float(buy_amt), 2))
        sell_totals.append(round(float(sell_amt), 2))

    return render_template(
        "analytics.html",
        results=results,
        labels=labels,
        d_counts=d_counts,
        r_counts=r_counts,
        buy_totals=buy_totals,
        sell_totals=sell_totals,
    )


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", debug=True, port=port)

