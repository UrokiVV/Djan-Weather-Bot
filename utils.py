"""
Утилиты для безопасной работы с кодировкой в Windows
"""
import sys


def safe_print(text: str):
    """
    Безопасный вывод текста в консоль с обработкой кодировки
    
    Args:
        text: Текст для вывода
    """
    try:
        print(text)
    except UnicodeEncodeError:
        # Если не удается вывести с русскими символами, выводим без них
        safe_text = text.encode('ascii', errors='ignore').decode('ascii')
        print(f"[ENCODED] {safe_text}")


def configure_console_encoding():
    """
    Настраивает кодировку консоли для Windows
    """
    if sys.platform == "win32":
        try:
            import os
            os.system("chcp 65001 > nul 2>&1")
        except:
            pass
