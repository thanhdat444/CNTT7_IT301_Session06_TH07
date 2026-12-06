"""Chương trình menu dòng lệnh minigame Shopee. Chạy: python main.py"""
from lac_xu import make_turns, add_turn, unique_v1, unique_v2, count_turns, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - MINIGAME LẮC XU =====")
    print("1. Ghi lượt tham gia")
    print("2. Danh sách người chơi")
    print("3. Số lượt của một người")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")

def text_user(turns, prompt):
    text = input(prompt)

    return add_turn(turns, text)

def display_turns(turns):
    print("1. Giải pháp 1 2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()

    if (choice == "1"):
        players = unique_v1(turns)
    elif (choice == "2"):
        players = unique_v2(turns)
    else:
        print("Lựa chọn không hợp lệ!!")
        return

    all_player = ""
    for player in players[:10]:
        if (all_player != ""):
            all_player += ", "

        all_player += f"{player:06d}"

    print(f"{len(players)} người chơi: {all_player}")

def show_benchmark():
    print(f"n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, timeit_v1, timeit_v2 in benchmark(SIZES):
        print(f"{n} | {timeit_v1:.1f} | {timeit_v2:.1f}")

def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    turn = make_turns()
    while True:
        show_menu()
        print("================================")
        choice = input("Chọn chức năng (1-5): ")

        match choice:
            case "1":
                try:
                    player = text_user(turn, "Mã người dùng: ")
                    print(f"Đã ghi lượt của {player:06d}. Tổng {count_turns(turn, player)} lượt")
                except ValueError as e:
                    print(f"Lỗi: {e}")
            case "2":
                display_turns(turn)
            case "3":
                try:
                    input_player = text_user([], "Mã người dùng: ")
                    count = count_turns(turn, input_player) 
                    print(f"Mã {input_player:06d} đã lắc {count} lượt")
                except ValueError as e:
                    print(f"Lỗi: {e}")
            case "4":
                show_benchmark()
            case "5":
                print("Cảm ơn vì đã dùng. Hẹn gặp lại!!")
                break
            case _:
                print("Lựa chọn của bạn không hợp lệ!!")


if __name__ == "__main__":
    main()
