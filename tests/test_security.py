from security import Budget
def test_hourly():
    b=Budget(hourly=1);assert b.admit('a',0);assert not b.admit('a',1);assert b.admit('a',3600)
def test_global():
    b=Budget(global_daily=1);assert b.admit('a',0);assert not b.admit('b',1);assert b.admit('b',86400)
def test_daily():
    b=Budget(hourly=10,daily=1);assert b.admit('a',0);assert not b.admit('a',3601)
