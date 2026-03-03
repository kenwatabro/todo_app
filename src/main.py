"""Todo App エントリーポイント。

対話型CLIインターフェースを提供する。
"""

import asyncio
import sys

from src.services.task_service import TaskService


def print_header():
    """アプリケーションヘッダーを表示する。"""
    print("\n" + "=" * 50)
    print("  📝 Todo App（Gemini AI搭載）")
    print("=" * 50)


def print_menu(ai_available: bool):
    """メインメニューを表示する。"""
    print("\n--- メニュー ---")
    print("1. タスク追加")
    print("2. タスク一覧")
    print("3. タスク完了")
    print("4. タスク削除")
    if ai_available:
        print("5. AI: 優先度提案")
        print("6. AI: タスク要約")
        print("7. AI: タスク補強（優先度＋カテゴリ）")
    else:
        print("5-7. AI機能（GEMINI_API_KEY未設定のため無効）")
    print("0. 終了")
    print("-" * 20)


def show_tasks(service: TaskService):
    """タスク一覧を表示する。"""
    tasks = service.list_tasks()
    if not tasks:
        print("\n📭 タスクがありません。")
        return

    print(f"\n📋 タスク一覧（{len(tasks)}件）")
    print("-" * 40)
    for task in tasks:
        print(f"  {task}")
    print("-" * 40)

    completed = sum(1 for t in tasks if t.completed)
    print(f"  完了: {completed}/{len(tasks)}")


def add_task(service: TaskService):
    """タスクを追加する。"""
    title = input("\nタスク名: ").strip()
    if not title:
        print("❌ タスク名を入力してください。")
        return

    description = input("説明（省略可）: ").strip()
    task = service.create_task(title, description)
    print(f"\n✅ タスクを追加しました: {task}")


def complete_task(service: TaskService):
    """タスクを完了にする。"""
    show_tasks(service)
    task_id = input("\n完了にするタスクのID（先頭数文字でOK）: ").strip()
    if not task_id:
        return

    result = service.complete_task(task_id)
    if result:
        print(f"\n✅ タスクを完了しました: {result}")
    else:
        print("❌ タスクが見つかりません。")


def delete_task(service: TaskService):
    """タスクを削除する。"""
    show_tasks(service)
    task_id = input("\n削除するタスクのID（先頭数文字でOK）: ").strip()
    if not task_id:
        return

    confirm = input(f"本当に削除しますか？ (y/N): ").strip().lower()
    if confirm != "y":
        print("キャンセルしました。")
        return

    if service.delete_task(task_id):
        print("\n✅ タスクを削除しました。")
    else:
        print("❌ タスクが見つかりません。")


async def ai_suggest_priority(service: TaskService):
    """AIでタスクの優先度を提案する。"""
    show_tasks(service)
    task_id = input("\n優先度を判定するタスクのID（先頭数文字でOK）: ").strip()
    if not task_id:
        return

    print("🤖 AIが優先度を判定中...")
    result = await service.ai_suggest_priority(task_id)
    if result:
        print(f"\n🤖 AI判定結果:")
        print(f"   優先度: {result.get('priority', '不明')}")
        print(f"   理由: {result.get('reason', 'なし')}")
    else:
        print("❌ タスクが見つからないか、AI判定に失敗しました。")


async def ai_summarize(service: TaskService):
    """AIでタスク一覧を要約する。"""
    print("🤖 AIがタスクを要約中...")
    summary = await service.ai_summarize()
    print(f"\n🤖 AI要約:\n{summary}")


async def ai_enhance(service: TaskService):
    """AIでタスクを補強する。"""
    show_tasks(service)
    task_id = input(
        "\n補強するタスクのID（先頭数文字でOK）: "
    ).strip()
    if not task_id:
        return

    print("🤖 AIがタスクを分析中...")
    task = await service.ai_enhance_task(task_id)
    if task:
        print(f"\n🤖 補強完了: {task}")
        print(f"   優先度: {task.priority}")
        print(f"   カテゴリ: {task.category}")
    else:
        print("❌ タスクが見つからないか、AI処理に失敗しました。")


async def main():
    """メインループ。"""
    service = TaskService()
    print_header()

    if service.ai_available:
        print("🤖 AI機能: 有効")
    else:
        print("⚠️  AI機能: 無効（.envにGEMINI_API_KEYを設定してください）")

    while True:
        print_menu(service.ai_available)
        choice = input("選択: ").strip()

        if choice == "1":
            add_task(service)
        elif choice == "2":
            show_tasks(service)
        elif choice == "3":
            complete_task(service)
        elif choice == "4":
            delete_task(service)
        elif choice == "5" and service.ai_available:
            await ai_suggest_priority(service)
        elif choice == "6" and service.ai_available:
            await ai_summarize(service)
        elif choice == "7" and service.ai_available:
            await ai_enhance(service)
        elif choice == "0":
            print("\n👋 お疲れさまでした！")
            break
        else:
            print("❌ 無効な選択です。")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 終了します。")
        sys.exit(0)
