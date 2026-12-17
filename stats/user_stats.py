"""ユーザー別の集計処理。"""

from peewee import Case, JOIN, fn

from models import Record, User


def user_ranking():
    """ユーザー別の総収支と勝率を集計して返す。

    勝率は、収支がプラス（回収額 > 投資額）になった記録の割合で
    計算する。記録がないユーザーも集計結果に含め、勝率は0.0%とする。

    Returns:
        dict: グラフ用のラベル・データと、表に表示するユーザー別集計。
    """
    total_balance = fn.COALESCE(
        fn.SUM(Record.payout - Record.investment),
        0,
    )
    record_count = fn.COUNT(Record.id)
    winning_record_count = fn.COALESCE(
        fn.SUM(
            Case(
                None,
                ((Record.payout > Record.investment, 1),),
                0,
            )
        ),
        0,
    )

    query = (
        User.select(
            User.id.alias("user_id"),
            User.name,
            total_balance.alias("total_balance"),
            record_count.alias("record_count"),
            winning_record_count.alias("winning_record_count"),
        )
        .join(Record, JOIN.LEFT_OUTER)
        .group_by(User.id, User.name)
        .order_by(total_balance.desc(), User.id)
        .dicts()
    )

    users = []
    for row in query:
        count = int(row["record_count"] or 0)
        winning_count = int(row["winning_record_count"] or 0)
        win_rate = round(winning_count / count * 100, 1) if count else 0.0

        users.append(
            {
                "name": row["name"],
                "total_balance": int(row["total_balance"] or 0),
                "record_count": count,
                "winning_record_count": winning_count,
                "win_rate": win_rate,
            }
        )

    return {
        "labels": [user["name"] for user in users],
        "balances": [user["total_balance"] for user in users],
        "win_rates": [user["win_rate"] for user in users],
        "users": users,
    }
