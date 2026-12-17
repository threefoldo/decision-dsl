"""Public spelling of the fundraiser's reply type in a decision program."""


def _convert(data, old, new):
    detail = data["additions"]
    if detail["exchange"] is None:
        return data
    exchange = dict(detail["exchange"])
    if new in exchange or old not in exchange:
        raise ValueError("A fundraiser reply must have one reply type")
    exchange[new] = exchange.pop(old)
    return dict(data, additions=dict(detail, exchange=exchange))


def display(data):
    return _convert(data, "answer", "replyType")


def decode(data):
    return _convert(data, "replyType", "answer")
