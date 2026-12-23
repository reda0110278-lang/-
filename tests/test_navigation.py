from src.core.navigation import NavigationController

def test_mandatory_back_scenarios():
    nav = NavigationController("home")
    nav.push("library")
    nav.push("story", {"id": 1})
    assert nav.pop().name == "library"

    nav2 = NavigationController("home")
    nav2.push("region", {"name": "بيت النظافة"})
    nav2.push("activity", {"id": "a1"})
    assert nav2.pop().name == "region"

    nav3 = NavigationController("home")
    nav3.push("region", {"name": "حديقة الأخلاق"})
    nav3.push("activity", {"id": "a2"})
    nav3.push("details", {"id": "d1"})
    assert nav3.pop().name == "activity"
    assert nav3.pop().name == "region"
    assert nav3.pop().name == "home"
    assert nav3.pop() is None
