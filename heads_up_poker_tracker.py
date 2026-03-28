import csv
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class HeadsUpPokerTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("双人德扑积分程序")
        self.root.geometry("1560x860")

        self.game_started = False
        self.round_number = 0
        self.records = []
        self.current_game = None
        self.auto_export_dir = Path(__file__).resolve().parent / "game record"

        self.player1_name = tk.StringVar(value="玩家1")
        self.player2_name = tk.StringVar(value="玩家2")

        self.player1_initial = tk.DoubleVar(value=1000)
        self.player2_initial = tk.DoubleVar(value=1000)

        self.player1_score = tk.DoubleVar(value=1000)
        self.player2_score = tk.DoubleVar(value=1000)

        self.bet1_var = tk.StringVar(value="0")
        self.bet2_var = tk.StringVar(value="0")
        self.return1_var = tk.StringVar(value="0")
        self.return2_var = tk.StringVar(value="0")
        self.collected_var = tk.BooleanVar(value=False)
        self.note_var = tk.StringVar(value="")

        self.buyin1_var = tk.StringVar(value="0")
        self.buyin2_var = tk.StringVar(value="0")
        self.buyin_note_var = tk.StringVar(value="")

        self.street_fields = (
            ("preflop", "翻前"),
            ("flop", "翻牌"),
            ("turn", "转牌"),
            ("river", "河牌"),
        )
        self.street_action_vars = {
            key: {
                "player1": tk.StringVar(value=""),
                "player2": tk.StringVar(value=""),
            }
            for key, _ in self.street_fields
        }
        self.round_outcome = None
        self.settlement_status_var = tk.StringVar(value="当前结算：待定")

        self.build_ui()
        self.setup_variable_traces()
        self.update_round_calculation_display()

    def build_ui(self):
        top_frame = ttk.LabelFrame(self.root, text="对局设置", padding=10)
        top_frame.pack(fill="x", padx=10, pady=8)

        ttk.Label(top_frame, text="玩家1姓名").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ttk.Entry(top_frame, textvariable=self.player1_name, width=14).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(top_frame, text="玩家1初始积分").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(top_frame, textvariable=self.player1_initial, width=12).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(top_frame, text="玩家2姓名").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        ttk.Entry(top_frame, textvariable=self.player2_name, width=14).grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(top_frame, text="玩家2初始积分").grid(row=0, column=6, padx=5, pady=5, sticky="w")
        ttk.Entry(top_frame, textvariable=self.player2_initial, width=12).grid(row=0, column=7, padx=5, pady=5)

        ttk.Button(top_frame, text="开始新对局", command=self.start_game).grid(row=0, column=8, padx=10, pady=5)

        status_frame = ttk.LabelFrame(self.root, text="当前积分", padding=10)
        status_frame.pack(fill="x", padx=10, pady=8)

        self.p1_status_label = ttk.Label(status_frame, text="玩家1：0 分", font=("Arial", 12, "bold"))
        self.p1_status_label.grid(row=0, column=0, padx=20, pady=8, sticky="w")

        self.p2_status_label = ttk.Label(status_frame, text="玩家2：0 分", font=("Arial", 12, "bold"))
        self.p2_status_label.grid(row=0, column=1, padx=20, pady=8, sticky="w")

        self.round_label = ttk.Label(status_frame, text="当前轮次：0", font=("Arial", 12))
        self.round_label.grid(row=0, column=2, padx=20, pady=8, sticky="w")

        self.p1_base_label = ttk.Label(status_frame, text="玩家1当前总底：0 分", font=("Arial", 11))
        self.p1_base_label.grid(row=1, column=0, padx=20, pady=4, sticky="w")

        self.p2_base_label = ttk.Label(status_frame, text="玩家2当前总底：0 分", font=("Arial", 11))
        self.p2_base_label.grid(row=1, column=1, padx=20, pady=4, sticky="w")

        record_frame = ttk.LabelFrame(self.root, text="本轮记录", padding=10)
        record_frame.pack(fill="x", padx=10, pady=8)

        ttk.Label(record_frame, text="玩家1下注").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ttk.Entry(record_frame, textvariable=self.bet1_var, width=12, state="readonly").grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(record_frame, text="玩家2下注").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(record_frame, textvariable=self.bet2_var, width=12, state="readonly").grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(record_frame, text="玩家1收回/赢得").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        ttk.Entry(record_frame, textvariable=self.return1_var, width=12, state="readonly").grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(record_frame, text="玩家2收回/赢得").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(record_frame, textvariable=self.return2_var, width=12, state="readonly").grid(row=1, column=3, padx=5, pady=5)

        ttk.Checkbutton(record_frame, text="本轮已收回/已结算", variable=self.collected_var, state="disabled").grid(
            row=0, column=4, padx=15, pady=5, sticky="w"
        )

        ttk.Label(record_frame, text="备注").grid(row=1, column=4, padx=5, pady=5, sticky="w")
        ttk.Entry(record_frame, textvariable=self.note_var, width=28).grid(row=1, column=5, padx=5, pady=5)

        ttk.Button(record_frame, text="记录本轮", command=self.add_round).grid(row=0, column=6, rowspan=2, padx=15, pady=5)

        settlement_frame = ttk.Frame(record_frame)
        settlement_frame.grid(row=2, column=0, columnspan=7, padx=5, pady=8, sticky="we")

        ttk.Label(settlement_frame, text="自动结算").pack(side="left", padx=(0, 8))
        ttk.Button(settlement_frame, text="玩家1赢", command=lambda: self.set_round_outcome("player1_win")).pack(side="left", padx=4)
        ttk.Button(settlement_frame, text="玩家2赢", command=lambda: self.set_round_outcome("player2_win")).pack(side="left", padx=4)
        ttk.Button(settlement_frame, text="平分", command=lambda: self.set_round_outcome("split")).pack(side="left", padx=4)
        ttk.Button(settlement_frame, text="玩家1 Fold", command=lambda: self.set_round_outcome("player1_fold")).pack(side="left", padx=4)
        ttk.Button(settlement_frame, text="玩家2 Fold", command=lambda: self.set_round_outcome("player2_fold")).pack(side="left", padx=4)
        ttk.Button(settlement_frame, text="清除结算", command=self.clear_round_outcome).pack(side="left", padx=4)
        ttk.Label(settlement_frame, textvariable=self.settlement_status_var).pack(side="left", padx=12)

        street_frame = ttk.LabelFrame(record_frame, text="四条街动作", padding=8)
        street_frame.grid(row=3, column=0, columnspan=7, padx=5, pady=8, sticky="we")

        ttk.Label(street_frame, text="街别").grid(row=0, column=0, padx=5, pady=4, sticky="w")
        ttk.Label(street_frame, text="玩家1动作").grid(row=0, column=1, padx=5, pady=4, sticky="w")
        ttk.Label(street_frame, text="玩家2动作").grid(row=0, column=2, padx=5, pady=4, sticky="w")

        for row_index, (key, label) in enumerate(self.street_fields, start=1):
            ttk.Label(street_frame, text=label).grid(row=row_index, column=0, padx=5, pady=4, sticky="w")
            ttk.Entry(
                street_frame,
                textvariable=self.street_action_vars[key]["player1"],
                width=44,
            ).grid(row=row_index, column=1, padx=5, pady=4, sticky="we")
            ttk.Entry(
                street_frame,
                textvariable=self.street_action_vars[key]["player2"],
                width=44,
            ).grid(row=row_index, column=2, padx=5, pady=4, sticky="we")

        buyin_frame = ttk.LabelFrame(self.root, text="比赛中买码", padding=10)
        buyin_frame.pack(fill="x", padx=10, pady=8)

        ttk.Label(buyin_frame, text="玩家1买码").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ttk.Entry(buyin_frame, textvariable=self.buyin1_var, width=12).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(buyin_frame, text="玩家2买码").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(buyin_frame, textvariable=self.buyin2_var, width=12).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(buyin_frame, text="买码备注").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        ttk.Entry(buyin_frame, textvariable=self.buyin_note_var, width=48).grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(buyin_frame, text="记录买码", command=self.add_buy_in).grid(row=0, column=6, padx=15, pady=5)

        table_frame = ttk.LabelFrame(self.root, text="对局明细", padding=10)
        table_frame.pack(fill="both", expand=True, padx=10, pady=8)

        columns = (
            "type",
            "round",
            "bet1",
            "bet2",
            "return1",
            "return2",
            "buyin1",
            "buyin2",
            "net1",
            "net2",
            "collected",
            "score1",
            "score2",
            "base1",
            "base2",
            "preflop",
            "flop",
            "turn",
            "river",
            "note",
        )

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)

        self.tree.heading("type", text="记录类型")
        self.tree.heading("round", text="轮次")
        self.tree.heading("bet1", text="玩家1下注")
        self.tree.heading("bet2", text="玩家2下注")
        self.tree.heading("return1", text="玩家1收回/赢得")
        self.tree.heading("return2", text="玩家2收回/赢得")
        self.tree.heading("buyin1", text="玩家1买码")
        self.tree.heading("buyin2", text="玩家2买码")
        self.tree.heading("net1", text="玩家1本次收支")
        self.tree.heading("net2", text="玩家2本次收支")
        self.tree.heading("collected", text="是否收回")
        self.tree.heading("score1", text="玩家1剩余积分")
        self.tree.heading("score2", text="玩家2剩余积分")
        self.tree.heading("base1", text="玩家1当前总底")
        self.tree.heading("base2", text="玩家2当前总底")
        self.tree.heading("preflop", text="翻前")
        self.tree.heading("flop", text="翻牌")
        self.tree.heading("turn", text="转牌")
        self.tree.heading("river", text="河牌")
        self.tree.heading("note", text="备注")

        self.tree.column("type", width=90, anchor="center")
        self.tree.column("round", width=60, anchor="center")
        self.tree.column("bet1", width=95, anchor="center")
        self.tree.column("bet2", width=95, anchor="center")
        self.tree.column("return1", width=115, anchor="center")
        self.tree.column("return2", width=115, anchor="center")
        self.tree.column("buyin1", width=95, anchor="center")
        self.tree.column("buyin2", width=95, anchor="center")
        self.tree.column("net1", width=105, anchor="center")
        self.tree.column("net2", width=105, anchor="center")
        self.tree.column("collected", width=90, anchor="center")
        self.tree.column("score1", width=110, anchor="center")
        self.tree.column("score2", width=110, anchor="center")
        self.tree.column("base1", width=120, anchor="center")
        self.tree.column("base2", width=120, anchor="center")
        self.tree.column("preflop", width=220, anchor="w")
        self.tree.column("flop", width=220, anchor="w")
        self.tree.column("turn", width=220, anchor="w")
        self.tree.column("river", width=220, anchor="w")
        self.tree.column("note", width=180, anchor="w")

        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        bottom_frame = ttk.Frame(self.root, padding=10)
        bottom_frame.pack(fill="x", padx=10, pady=8)

        ttk.Button(bottom_frame, text="删除最后一条记录", command=self.delete_last_record).pack(side="left", padx=5)
        ttk.Button(bottom_frame, text="结束对局并导出", command=self.end_and_export).pack(side="right", padx=5)

        self.update_status()

    def start_game(self):
        try:
            p1 = float(self.player1_initial.get())
            p2 = float(self.player2_initial.get())
        except ValueError:
            messagebox.showerror("错误", "初始积分必须是数字。")
            return

        if p1 < 0 or p2 < 0:
            messagebox.showerror("错误", "初始积分不能为负数。")
            return

        auto_export_path = None
        if self.current_game and not self.current_game.get("exported") and self.records:
            try:
                auto_export_path = self.export_to_auto_path()
                self.current_game["exported"] = True
            except Exception as e:
                messagebox.showerror("自动导出失败", f"无法自动保存上一个对局：{e}")
                return

        self.current_game = {
            "player1_name": self.normalize_player_name(self.player1_name.get(), "玩家1"),
            "player2_name": self.normalize_player_name(self.player2_name.get(), "玩家2"),
            "player1_initial": p1,
            "player2_initial": p2,
            "start_time": datetime.now(),
            "exported": False,
        }
        self.player1_score.set(p1)
        self.player2_score.set(p2)
        self.records = []
        self.round_number = 0
        self.game_started = True

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.clear_inputs()
        self.update_status()

        if auto_export_path:
            messagebox.showinfo("成功", f"上一对局已自动导出：\n{auto_export_path}\n\n新对局已开始。")
        else:
            messagebox.showinfo("成功", "新对局已开始。")

    def setup_variable_traces(self):
        for key, _ in self.street_fields:
            self.street_action_vars[key]["player1"].trace_add("write", self.on_round_inputs_changed)
            self.street_action_vars[key]["player2"].trace_add("write", self.on_round_inputs_changed)

    def on_round_inputs_changed(self, *_args):
        self.update_round_calculation_display()

    def set_round_outcome(self, outcome):
        self.round_outcome = outcome
        self.update_round_calculation_display()

    def clear_round_outcome(self):
        self.round_outcome = None
        self.update_round_calculation_display()

    def add_round(self):
        if not self.game_started:
            messagebox.showwarning("提示", "请先点击“开始新对局”。")
            return

        try:
            street_amounts, bet1, bet2 = self.get_round_amounts(strict=True)
        except ValueError:
            messagebox.showerror("错误", "四条街动作里只能填写非负数字。")
            return

        if bet1 == 0 and bet2 == 0:
            messagebox.showwarning("提示", "请先在四条街动作里填写本轮投入金额。")
            return

        if bet1 > self.player1_score.get():
            messagebox.showerror("错误", f"{self.get_player_display_name(1)} 的下注超过当前积分。")
            return

        if bet2 > self.player2_score.get():
            messagebox.showerror("错误", f"{self.get_player_display_name(2)} 的下注超过当前积分。")
            return

        note = self.note_var.get().strip()
        street_details = self.get_street_details()
        outcome, _status_text = self.get_effective_round_outcome(street_amounts)
        return1, return2, collected = self.calculate_round_returns(bet1, bet2, outcome)

        if not collected:
            messagebox.showwarning(
                "提示",
                "当前无法自动结算本轮。请继续填写动作金额形成可推断的弃牌结果，或点击“玩家1赢 / 玩家2赢 / 平分 / Fold”按钮。",
            )
            return

        net1 = return1 - bet1
        net2 = return2 - bet2
        score_delta1 = net1 if collected else -bet1
        score_delta2 = net2 if collected else -bet2
        base1, base2 = self.get_current_base_totals()

        new_score1 = self.player1_score.get() + score_delta1
        new_score2 = self.player2_score.get() + score_delta2

        self.player1_score.set(new_score1)
        self.player2_score.set(new_score2)

        self.round_number += 1

        record = {
            "type": "牌局",
            "round": self.round_number,
            "bet1": bet1,
            "bet2": bet2,
            "return1": return1,
            "return2": return2,
            "buyin1": 0.0,
            "buyin2": 0.0,
            "net1": net1,
            "net2": net2,
            "score_delta1": score_delta1,
            "score_delta2": score_delta2,
            "collected": "是" if collected else "否",
            "score1": new_score1,
            "score2": new_score2,
            "base1": base1,
            "base2": base2,
            "preflop": street_details["preflop"],
            "flop": street_details["flop"],
            "turn": street_details["turn"],
            "river": street_details["river"],
            "note": note,
        }

        self.records.append(record)
        self.insert_record_to_tree(record)
        self.clear_round_inputs()
        self.update_status()

    def add_buy_in(self):
        if not self.game_started:
            messagebox.showwarning("提示", "请先点击“开始新对局”。")
            return

        try:
            buyin1 = float(self.buyin1_var.get())
            buyin2 = float(self.buyin2_var.get())
        except ValueError:
            messagebox.showerror("错误", "买码金额必须是数字。")
            return

        if buyin1 < 0 or buyin2 < 0:
            messagebox.showerror("错误", "买码金额不能为负数。")
            return

        if buyin1 == 0 and buyin2 == 0:
            messagebox.showwarning("提示", "请至少填写一位玩家的买码金额。")
            return

        note = self.buyin_note_var.get().strip()
        new_score1 = self.player1_score.get() + buyin1
        new_score2 = self.player2_score.get() + buyin2
        current_base1, current_base2 = self.get_current_base_totals()
        base1 = current_base1 + buyin1
        base2 = current_base2 + buyin2

        self.player1_score.set(new_score1)
        self.player2_score.set(new_score2)

        record = {
            "type": "买码",
            "round": "",
            "bet1": 0.0,
            "bet2": 0.0,
            "return1": 0.0,
            "return2": 0.0,
            "buyin1": buyin1,
            "buyin2": buyin2,
            "net1": buyin1,
            "net2": buyin2,
            "score_delta1": buyin1,
            "score_delta2": buyin2,
            "collected": "-",
            "score1": new_score1,
            "score2": new_score2,
            "base1": base1,
            "base2": base2,
            "preflop": "",
            "flop": "",
            "turn": "",
            "river": "",
            "note": note,
        }

        self.records.append(record)
        self.insert_record_to_tree(record)
        self.clear_buy_in_inputs()
        self.update_status()

    def delete_last_record(self):
        if not self.records:
            messagebox.showwarning("提示", "当前没有可删除的记录。")
            return

        last = self.records.pop()

        self.player1_score.set(self.player1_score.get() - last["score_delta1"])
        self.player2_score.set(self.player2_score.get() - last["score_delta2"])

        children = self.tree.get_children()
        if children:
            self.tree.delete(children[-1])

        if last["type"] == "牌局":
            self.round_number -= 1

        self.update_status()
        messagebox.showinfo("成功", "已删除最后一条记录。")

    def end_and_export(self):
        if not self.current_game:
            messagebox.showwarning("提示", "还没有开始对局。")
            return

        if not self.records:
            messagebox.showwarning("提示", "没有记录可导出。")
            return

        default_name = self.build_export_filename()
        file_path = filedialog.asksaveasfilename(
            title="导出对局记录",
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV 文件", "*.csv")],
        )

        if not file_path:
            return

        try:
            self.export_records(file_path)
            self.current_game["exported"] = True
            self.game_started = False
            messagebox.showinfo("导出成功", f"对局记录已导出：\n{file_path}")
        except Exception as e:
            messagebox.showerror("导出失败", f"导出时出错：{e}")

    def update_status(self):
        base1, base2 = self.get_current_base_totals()
        self.p1_status_label.config(
            text=f"{self.get_player_display_name(1)}：{self.format_num(self.player1_score.get())} 分"
        )
        self.p2_status_label.config(
            text=f"{self.get_player_display_name(2)}：{self.format_num(self.player2_score.get())} 分"
        )
        self.p1_base_label.config(
            text=f"{self.get_player_display_name(1)}当前总底：{self.format_num(base1)} 分"
        )
        self.p2_base_label.config(
            text=f"{self.get_player_display_name(2)}当前总底：{self.format_num(base2)} 分"
        )
        self.round_label.config(text=f"当前轮次：{self.round_number}")

    def clear_inputs(self):
        self.clear_round_inputs()
        self.clear_buy_in_inputs()

    def clear_round_inputs(self):
        self.round_outcome = None
        self.bet1_var.set("0")
        self.bet2_var.set("0")
        self.return1_var.set("0")
        self.return2_var.set("0")
        self.collected_var.set(False)
        self.note_var.set("")
        self.settlement_status_var.set("当前结算：待定")
        for key, _ in self.street_fields:
            self.street_action_vars[key]["player1"].set("")
            self.street_action_vars[key]["player2"].set("")

    def clear_buy_in_inputs(self):
        self.buyin1_var.set("0")
        self.buyin2_var.set("0")
        self.buyin_note_var.set("")

    def get_player_display_name(self, player_index):
        if self.current_game:
            return self.current_game[f"player{player_index}_name"]

        if player_index == 1:
            return self.normalize_player_name(self.player1_name.get(), "玩家1")
        return self.normalize_player_name(self.player2_name.get(), "玩家2")

    def get_current_base_totals(self):
        initial1, initial2 = self.get_initial_base_totals()
        buyin1 = sum(record["buyin1"] for record in self.records)
        buyin2 = sum(record["buyin2"] for record in self.records)
        return initial1 + buyin1, initial2 + buyin2

    def get_initial_base_totals(self):
        if self.current_game:
            return self.current_game["player1_initial"], self.current_game["player2_initial"]

        try:
            return float(self.player1_initial.get()), float(self.player2_initial.get())
        except (ValueError, tk.TclError):
            return 0.0, 0.0

    def parse_street_amount(self, value, strict=False):
        value = value.strip()
        if not value:
            return 0.0

        try:
            amount = float(value)
        except ValueError:
            if strict:
                raise ValueError("invalid street amount")
            return None

        if amount < 0:
            if strict:
                raise ValueError("negative street amount")
            return None

        return amount

    def get_round_amounts(self, strict=False):
        street_amounts = {}
        bet1 = 0.0
        bet2 = 0.0

        for key, _label in self.street_fields:
            player1_amount = self.parse_street_amount(self.street_action_vars[key]["player1"].get(), strict=strict)
            player2_amount = self.parse_street_amount(self.street_action_vars[key]["player2"].get(), strict=strict)

            if player1_amount is None or player2_amount is None:
                return None, None, None

            street_amounts[key] = {
                "player1": player1_amount,
                "player2": player2_amount,
            }
            bet1 += player1_amount
            bet2 += player2_amount

        return street_amounts, bet1, bet2

    def infer_outcome_from_streets(self, street_amounts):
        street_order = [key for key, _ in self.street_fields]

        for index in range(len(street_order) - 1, -1, -1):
            current = street_amounts[street_order[index]]
            player1_amount = current["player1"]
            player2_amount = current["player2"]

            if player1_amount == player2_amount:
                continue

            later_has_action = any(
                street_amounts[street_order[later_index]]["player1"] > 0
                or street_amounts[street_order[later_index]]["player2"] > 0
                for later_index in range(index + 1, len(street_order))
            )
            if later_has_action:
                return None

            return "player1_win" if player1_amount > player2_amount else "player2_win"

        return None

    def get_round_outcome_label(self, outcome, inferred=False):
        labels = {
            "player1_win": f"{self.get_player_display_name(1)}获胜",
            "player2_win": f"{self.get_player_display_name(2)}获胜",
            "split": "双方平分",
            "player1_fold": f"{self.get_player_display_name(1)} Fold，{self.get_player_display_name(2)}获胜",
            "player2_fold": f"{self.get_player_display_name(2)} Fold，{self.get_player_display_name(1)}获胜",
        }
        label = labels.get(outcome, "待定")
        if inferred and outcome:
            return f"当前结算：{label}（按动作自动推断）"
        return f"当前结算：{label}"

    def get_effective_round_outcome(self, street_amounts):
        if self.round_outcome:
            return self.round_outcome, self.get_round_outcome_label(self.round_outcome)

        inferred_outcome = self.infer_outcome_from_streets(street_amounts)
        if inferred_outcome:
            return inferred_outcome, self.get_round_outcome_label(inferred_outcome, inferred=True)

        return None, "当前结算：待定"

    def calculate_round_returns(self, bet1, bet2, outcome):
        total_pot = bet1 + bet2
        if total_pot <= 0 or not outcome:
            return 0.0, 0.0, False

        if outcome in ("player1_win", "player2_fold"):
            return total_pot, 0.0, True
        if outcome in ("player2_win", "player1_fold"):
            return 0.0, total_pot, True
        if outcome == "split":
            split_amount = total_pot / 2
            return split_amount, split_amount, True

        return 0.0, 0.0, False

    def update_round_calculation_display(self):
        street_amounts, bet1, bet2 = self.get_round_amounts(strict=False)
        if street_amounts is None:
            self.bet1_var.set("")
            self.bet2_var.set("")
            self.return1_var.set("")
            self.return2_var.set("")
            self.collected_var.set(False)
            self.settlement_status_var.set("当前结算：动作金额格式错误")
            return

        outcome, status_text = self.get_effective_round_outcome(street_amounts)
        return1, return2, collected = self.calculate_round_returns(bet1, bet2, outcome)

        self.bet1_var.set(self.format_num(bet1))
        self.bet2_var.set(self.format_num(bet2))
        self.return1_var.set(self.format_num(return1))
        self.return2_var.set(self.format_num(return2))
        self.collected_var.set(collected)
        self.settlement_status_var.set(status_text)

    def get_street_details(self):
        return {
            key: self.build_street_summary(
                self.street_action_vars[key]["player1"].get().strip(),
                self.street_action_vars[key]["player2"].get().strip(),
            )
            for key, _ in self.street_fields
        }

    def build_street_summary(self, player1_action, player2_action):
        actions = []
        if player1_action:
            actions.append(f"{self.get_player_display_name(1)}: {player1_action}")
        if player2_action:
            actions.append(f"{self.get_player_display_name(2)}: {player2_action}")
        return " | ".join(actions)

    def insert_record_to_tree(self, record):
        self.tree.insert("", "end", values=self.build_record_row(record))

    def build_record_row(self, record):
        is_round = record["type"] == "牌局"

        return (
            record["type"],
            record["round"] if is_round else "",
            self.format_num(record["bet1"]) if is_round else "",
            self.format_num(record["bet2"]) if is_round else "",
            self.format_num(record["return1"]) if is_round else "",
            self.format_num(record["return2"]) if is_round else "",
            self.format_num(record["buyin1"]) if record["buyin1"] else "",
            self.format_num(record["buyin2"]) if record["buyin2"] else "",
            self.format_num(record["net1"]),
            self.format_num(record["net2"]),
            record["collected"],
            self.format_num(record["score1"]),
            self.format_num(record["score2"]),
            self.format_num(record["base1"]),
            self.format_num(record["base2"]),
            record["preflop"],
            record["flop"],
            record["turn"],
            record["river"],
            record["note"],
        )

    def export_to_auto_path(self):
        self.auto_export_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.build_unique_export_path(self.auto_export_dir)
        self.export_records(file_path)
        return file_path

    def build_unique_export_path(self, directory):
        base_path = directory / self.build_export_filename()
        if not base_path.exists():
            return base_path

        counter = 1
        while True:
            candidate = base_path.with_name(f"{base_path.stem}_{counter}{base_path.suffix}")
            if not candidate.exists():
                return candidate
            counter += 1

    def build_export_filename(self):
        if not self.current_game:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            return f"德扑对局记录_{timestamp}.csv"

        timestamp = self.current_game["start_time"].strftime("%Y%m%d_%H%M%S")
        player1 = self.sanitize_filename_part(self.current_game["player1_name"])
        player2 = self.sanitize_filename_part(self.current_game["player2_name"])
        return f"德扑对局记录_{player1}_vs_{player2}_{timestamp}.csv"

    def export_records(self, file_path):
        round_records = [record for record in self.records if record["type"] == "牌局"]
        buyin_records = [record for record in self.records if record["type"] == "买码"]

        total_bet1 = sum(record["bet1"] for record in round_records)
        total_bet2 = sum(record["bet2"] for record in round_records)
        total_return1 = sum(record["return1"] for record in round_records)
        total_return2 = sum(record["return2"] for record in round_records)
        total_round_net1 = sum(record["net1"] for record in round_records)
        total_round_net2 = sum(record["net2"] for record in round_records)
        total_buyin1 = sum(record["buyin1"] for record in buyin_records)
        total_buyin2 = sum(record["buyin2"] for record in buyin_records)
        total_change1 = sum(record["score_delta1"] for record in self.records)
        total_change2 = sum(record["score_delta2"] for record in self.records)
        current_base1, current_base2 = self.get_current_base_totals()

        with open(file_path, "w", newline="", encoding="utf-8-sig") as file_obj:
            writer = csv.writer(file_obj)

            writer.writerow(["双人德扑对局汇总"])
            writer.writerow(["开始时间", self.current_game["start_time"].strftime("%Y-%m-%d %H:%M:%S")])
            writer.writerow(["导出时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            writer.writerow([])

            writer.writerow(["玩家1", self.current_game["player1_name"]])
            writer.writerow(["初始积分", self.format_num(self.current_game["player1_initial"])])
            writer.writerow(["最终积分", self.format_num(self.player1_score.get())])
            writer.writerow(["当前总底", self.format_num(current_base1)])
            writer.writerow(["总下注", self.format_num(total_bet1)])
            writer.writerow(["总收回/赢得", self.format_num(total_return1)])
            writer.writerow(["总买码", self.format_num(total_buyin1)])
            writer.writerow(["牌局总收支", self.format_num(total_round_net1)])
            writer.writerow(["总积分变动", self.format_num(total_change1)])
            writer.writerow([])

            writer.writerow(["玩家2", self.current_game["player2_name"]])
            writer.writerow(["初始积分", self.format_num(self.current_game["player2_initial"])])
            writer.writerow(["最终积分", self.format_num(self.player2_score.get())])
            writer.writerow(["当前总底", self.format_num(current_base2)])
            writer.writerow(["总下注", self.format_num(total_bet2)])
            writer.writerow(["总收回/赢得", self.format_num(total_return2)])
            writer.writerow(["总买码", self.format_num(total_buyin2)])
            writer.writerow(["牌局总收支", self.format_num(total_round_net2)])
            writer.writerow(["总积分变动", self.format_num(total_change2)])
            writer.writerow([])

            writer.writerow(["详细记录"])
            writer.writerow([
                "记录类型",
                "轮次",
                "玩家1下注",
                "玩家2下注",
                "玩家1收回/赢得",
                "玩家2收回/赢得",
                "玩家1买码",
                "玩家2买码",
                "玩家1本次收支",
                "玩家2本次收支",
                "是否收回",
                "玩家1剩余积分",
                "玩家2剩余积分",
                "玩家1当前总底",
                "玩家2当前总底",
                "翻前",
                "翻牌",
                "转牌",
                "河牌",
                "备注",
            ])

            for record in self.records:
                writer.writerow(self.build_record_row(record))

    @staticmethod
    def normalize_player_name(name, fallback):
        name = name.strip()
        return name if name else fallback

    @staticmethod
    def sanitize_filename_part(text):
        invalid_chars = '<>:"/\\|?*'
        cleaned = "".join("_" if char in invalid_chars else char for char in text.strip())
        return cleaned or "player"

    @staticmethod
    def format_num(num):
        if float(num).is_integer():
            return str(int(num))
        return f"{num:.2f}"


if __name__ == "__main__":
    root = tk.Tk()
    app = HeadsUpPokerTracker(root)
    root.mainloop()
