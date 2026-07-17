from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Race(db.Model):
    __tablename__ = "Race"

    RaceID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    State = db.Column(db.String(15))
    Position = db.Column(db.String(15))
    SPECIAL = db.Column(db.String(1))
    Runoff = db.Column(db.String(1))
    RepublicanCandidateName = db.Column(db.String(30))
    DemocraticCandidateName = db.Column(db.String(30))
    LibertarianCandidateName = db.Column(db.String(30))
    GreenCandidateName = db.Column(db.String(30))

    trades = db.relationship("Trade", backref="race", lazy=True)
    outcome = db.relationship("Outcome", backref="race", uselist=False, lazy=True)


class Trade(db.Model):
    __tablename__ = "Trade"

    TradeID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    RaceID = db.Column(db.Integer, db.ForeignKey("Race.RaceID"), nullable=False)
    StockTradeTime = db.Column(db.DateTime)
    AccountID = db.Column(db.String(45))
    BuyOrSell = db.Column(db.String(1))
    PartyBeingTraded = db.Column(db.String(1))
    NetDirection = db.Column(db.String(1))
    Amount = db.Column(db.Numeric(7, 3), nullable=False)
    Shares = db.Column(db.Integer, nullable=False)
    Price = db.Column(db.Numeric(6, 5), nullable=False)


class Outcome(db.Model):
    __tablename__ = "Outcome"

    RaceID = db.Column(db.Integer, db.ForeignKey("Race.RaceID"), primary_key=True)
    PartyOfCandidateWhoWon = db.Column(db.String(1))
    MarginOfVictory = db.Column(db.Numeric(4, 2))
    NameOfCandidateWhoWon = db.Column(db.String(30))
    RepublicanCandidatePercentage = db.Column(db.Numeric(5, 2))
    DemocraticCandidatePercentage = db.Column(db.Numeric(5, 2))
    LibertarianCandidatePercentage = db.Column(db.Numeric(5, 2))
    GreenCandidatePercentage = db.Column(db.Numeric(5, 2))
