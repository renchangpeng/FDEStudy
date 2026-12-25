from collections import Counter

ISSUE_MAPPING = {
    "续航问题": "续航问题",

    "佩戴舒适度问题（耳塞设计不合理、耳朵疼）": "佩戴问题",
    "佩戴稳固性差/容易掉落": "佩戴问题",

    "蓝牙连接不稳定/自动断开": "蓝牙连接问题",

    "充电速度慢": "充电问题",

    "通话/麦克风效果差": "通话问题",

    "降噪效果不佳": "降噪问题",

    "音量偏小": "音量问题",

    "左右耳声音异常（单耳无声/音量不平衡）": "声道异常",

    "充电盒体积大/不便携": "充电盒问题",
    "充电盒电量显示不准确": "充电盒问题",

    "音画不同步/延迟明显": "延迟问题",

    "外壳易沾指纹/不耐脏": "外观问题",

    "音质问题（高音刺耳）": "音质问题",

    "说明书不清晰": "使用说明问题",

    "耳机发热明显": "发热问题",

    # Day22：新版 Prompt 类别别名
    "蓝牙连接不稳定/断连": "蓝牙连接问题",
    "通话/麦克风问题": "通话问题",
    "续航不足": "续航问题",
    "佩戴舒适度/耳塞设计问题": "佩戴问题",
    "声道不平衡": "声道异常",
    "音画不同步/延迟": "延迟问题",
    "音质问题": "音质问题",
    "耳机发热": "发热问题",
}

def normalize_issue(issue: str) -> str:
    return ISSUE_MAPPING.get(issue, issue)

def test_normalize_issue():
    assert normalize_issue(
        "佩戴舒适度问题（耳塞设计不合理、耳朵疼）"
    ) == "佩戴问题"

    assert normalize_issue(
        "佩戴稳固性差/容易掉落"
    ) == "佩戴问题"

    assert normalize_issue(
        "左右耳声音异常（单耳无声/音量不平衡）"
    ) == "声道异常"

    assert normalize_issue("未知问题") == "未知问题"


def count_issues(issues: list[str]) -> Counter:
    return Counter(
        normalize_issue(issue)
        for issue in issues
    )

def test_count_issues():
    issues = [
        "佩戴舒适度问题（耳塞设计不合理、耳朵疼）",
        "佩戴稳固性差/容易掉落",
        "续航问题",
        "未知问题"
    ]

    result = count_issues(issues)

    assert result["佩戴问题"] == 2
    assert result["续航问题"] == 1
    assert result["未知问题"] == 1


def test_normalize_v2():
    assert normalize_issue("续航不足") == "续航问题"
    assert normalize_issue("声道不平衡") == "声道异常"
    assert normalize_issue("硬件故障") == "硬件故障"
    assert normalize_issue("蓝牙连接不稳定/断连") == "蓝牙连接问题"

