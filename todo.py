import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class TodoManager:
    def __init__(self, storage_file: str = "todos.json"):
        self.storage_file = storage_file
        self.todos: List[Dict] = self._load_todos()

    def _load_todos(self) -> List[Dict]:
        if not os.path.exists(self.storage_file):
            return []
        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _save_todos(self) -> None:
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(self.todos, f, ensure_ascii=False, indent=2)

    def add_todo(self, title: str, description: str = "", priority: str = "medium") -> Dict:
        todo = {
            "id": self._generate_id(),
            "title": title,
            "description": description,
            "priority": priority,
            "completed": False,
            "created_at": datetime.now().isoformat(),
            "completed_at": None,
        }
        self.todos.append(todo)
        self._save_todos()
        return todo

    def _generate_id(self) -> int:
        if not self.todos:
            return 1
        return max(todo["id"] for todo in self.todos) + 1

    def list_todos(self, filter_status: Optional[str] = None) -> List[Dict]:
        if filter_status == "completed":
            return [t for t in self.todos if t["completed"]]
        elif filter_status == "pending":
            return [t for t in self.todos if not t["completed"]]
        return self.todos.copy()

    def mark_complete(self, todo_id: int) -> bool:
        for todo in self.todos:
            if todo["id"] == todo_id:
                todo["completed"] = True
                todo["completed_at"] = datetime.now().isoformat()
                self._save_todos()
                return True
        return False

    def delete_todo(self, todo_id: int) -> bool:
        original_len = len(self.todos)
        self.todos = [t for t in self.todos if t["id"] != todo_id]
        if len(self.todos) < original_len:
            self._save_todos()
            return True
        return False

    def update_todo(self, todo_id: int, **kwargs) -> Optional[Dict]:
        for todo in self.todos:
            if todo["id"] == todo_id:
                for key, value in kwargs.items():
                    if key in ("title", "description", "priority"):
                        todo[key] = value
                self._save_todos()
                return todo
        return None

    def search_todos(self, keyword: str) -> List[Dict]:
        keyword = keyword.lower()
        results = []
        for todo in self.todos:
            if (keyword in todo["title"].lower()
                    or keyword in todo["description"].lower()):
                results.append(todo)
        return results

    def get_statistics(self) -> Dict:
        total = len(self.todos)
        completed = sum(1 for t in self.todos if t["completed"])
        pending = total - completed
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": f"{(completed / total * 100):.1f}%" if total > 0 else "0.0%",
        }


def print_menu():
    print("\n" + "=" * 40)
    print("       待办事项管理系统 (Todo App)")
    print("=" * 40)
    print("  1. 添加待办事项")
    print("  2. 查看所有待办")
    print("  3. 查看待完成事项")
    print("  4. 查看已完成事项")
    print("  5. 标记事项完成")
    print("  6. 删除事项")
    print("  7. 查看统计")
    print("  8. 搜索待办事项")
    print("  9. 编辑事项")
    print("  0. 退出")
    print("=" * 40)


def print_todo(todo: Dict):
    status = "[✓]" if todo["completed"] else "[ ]"
    priority_map = {"high": "高", "medium": "中", "low": "低"}
    priority_label = priority_map.get(todo["priority"], todo["priority"])
    print(f"  {status} ID:{todo['id']} 优先级:{priority_label}  {todo['title']}")
    if todo["description"]:
        print(f"        描述: {todo['description']}")
    print(f"        创建时间: {todo['created_at']}")
    if todo["completed_at"]:
        print(f"        完成时间: {todo['completed_at']}")


def main():
    manager = TodoManager()

    while True:
        print_menu()
        choice = input("请选择操作 (0-9): ").strip()

        if choice == "0":
            print("感谢使用，再见！")
            break

        elif choice == "1":
            title = input("请输入待办标题: ").strip()
            if not title:
                print("标题不能为空！")
                continue
            description = input("请输入描述 (可选): ").strip()
            priority = input("请输入优先级 (high/medium/low, 默认medium): ").strip() or "medium"
            todo = manager.add_todo(title, description, priority)
            print(f"\n✓ 添加成功！事项 ID: {todo['id']}")

        elif choice == "2":
            todos = manager.list_todos()
            print(f"\n--- 所有事项 (共 {len(todos)} 项) ---")
            for todo in todos:
                print_todo(todo)

        elif choice == "3":
            todos = manager.list_todos("pending")
            print(f"\n--- 待完成事项 (共 {len(todos)} 项) ---")
            for todo in todos:
                print_todo(todo)

        elif choice == "4":
            todos = manager.list_todos("completed")
            print(f"\n--- 已完成事项 (共 {len(todos)} 项) ---")
            for todo in todos:
                print_todo(todo)

        elif choice == "5":
            try:
                todo_id = int(input("请输入要标记完成的事项ID: ").strip())
                if manager.mark_complete(todo_id):
                    print(f"\n✓ 事项 {todo_id} 已标记完成！")
                else:
                    print(f"\n✗ 未找到 ID 为 {todo_id} 的事项")
            except ValueError:
                print("请输入有效的数字ID！")

        elif choice == "6":
            try:
                todo_id = int(input("请输入要删除的事项ID: ").strip())
                if manager.delete_todo(todo_id):
                    print(f"\n✓ 事项 {todo_id} 已删除！")
                else:
                    print(f"\n✗ 未找到 ID 为 {todo_id} 的事项")
            except ValueError:
                print("请输入有效的数字ID！")

        elif choice == "7":
            stats = manager.get_statistics()
            print("\n--- 统计信息 ---")
            print(f"  总计: {stats['total']} 项")
            print(f"  已完成: {stats['completed']} 项")
            print(f"  待完成: {stats['pending']} 项")
            print(f"  完成率: {stats['completion_rate']}")

        elif choice == "8":
            keyword = input("请输入搜索关键词: ").strip()
            if not keyword:
                print("关键词不能为空！")
                continue
            todos = manager.search_todos(keyword)
            print(f"\n--- 搜索结果 (共 {len(todos)} 项) ---")
            for todo in todos:
                print_todo(todo)

        elif choice == "9":
            try:
                todo_id = int(input("请输入要编辑的事项ID: ").strip())
                todo = manager.update_todo(
                    todo_id,
                    title=input("新标题 (留空不修改): ").strip() or None,
                    description=input("新描述 (留空不修改): ").strip() or None,
                    priority=input("新优先级 high/medium/low (留空不修改): ").strip() or None,
                )
                if todo:
                    print(f"\n✓ 事项 {todo_id} 已更新！")
                else:
                    print(f"\n✗ 未找到 ID 为 {todo_id} 的事项")
            except ValueError:
                print("请输入有效的数字ID！")

        else:
            print("无效选择，请重试！")


if __name__ == "__main__":
    main()
