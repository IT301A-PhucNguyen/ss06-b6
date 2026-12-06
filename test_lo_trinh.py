"""4 test cho Route.insert (chạy: pytest -q)."""
import random

from lo_trinh import Route


def make_route(*stops):
    route = Route()
    for stop in stops:
        route.append(stop)
    return route


def test_chen_giua_khong_mat_diem():
    route = make_route("Đón khách", "Bến Thành", "Sân bay")
    route.insert(1, "Chợ Lớn")
    assert route.stops() == ["Đón khách", "Chợ Lớn", "Bến Thành", "Sân bay"]
    assert route.moves == 2          # size - index = 3 - 1
    assert len(route) == 4


def test_chen_khi_day_phai_mo_rong():
    route = make_route("A", "B", "C", "D")          # sức chứa 4, đã đầy
    assert route._capacity == 4 and len(route) == 4
    route.insert(2, "X")                             # không được IndexError
    assert route.stops() == ["A", "B", "X", "C", "D"]
    assert route._capacity == 8 and route.copies >= 4
    route.insert(0, "Y")
    assert route.stops() == ["Y", "A", "B", "X", "C", "D"]


def test_chi_so_am():
    route = make_route("A", "B", "C")
    route.insert(-1, "X")                            # trước điểm cuối
    assert route.stops() == ["A", "B", "X", "C"]
    route.insert(-99, "Y")                           # nhỏ hơn -len thì chèn đầu
    assert route.stops() == ["Y", "A", "B", "X", "C"]
    route.insert(-len(route), "Z")                   # đúng -len thì cũng là đầu
    assert route.stops()[0] == "Z" and len(route) == 6


def test_rong_chi_so_vuot_va_giong_list_insert():
    route = Route()
    route.insert(5, "A")                             # lộ trình rỗng
    assert route.stops() == ["A"]
    route.insert(99, "B")                            # lớn hơn len thì chèn cuối
    assert route.stops() == ["A", "B"] and route.moves == 0
    # đối chiếu với list.insert trên nhiều thao tác ngẫu nhiên (chỉ dùng trong test)
    random.seed(11)
    route, expected = Route(), []
    for step in range(300):
        index = random.randint(-12, 12)
        route.insert(index, step)
        expected.insert(index, step)
        assert route.stops() == expected
