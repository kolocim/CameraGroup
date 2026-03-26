# -*- coding: utf-8 -*-
"""
Тест для скрипта organize_cameras.py
Запуск:
  "C:\Program Files\Autodesk\Maya2026\bin\mayapy.exe" test_standalone.py
"""
import sys
import os

# Инициализируем Maya standalone
import maya.standalone
maya.standalone.initialize(name="python")

import maya.cmds as cmds

# Путь к тестовой сцене
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_SCENE = os.path.join(SCRIPT_DIR, "Test", "CameraTest01.ma")


def run_test():
    test_passed = True
    
    # Открываем тестовую сцену
    print(f"=== Открываем сцену: {TEST_SCENE} ===")
    if not os.path.exists(TEST_SCENE):
        print(f"ОШИБКА: Файл сцены не найден: {TEST_SCENE}")
        maya.standalone.uninitialize()
        sys.exit(1)
    
    cmds.file(TEST_SCENE, open=True, force=True)
    
    # Получаем список всех камер до обработки
    all_cameras_before = cmds.ls(type="camera")
    print(f"Камеры в сцене: {all_cameras_before}")
    print(f"Всего камер: {len(all_cameras_before)}")
    
    # Получаем выделенные камеры (если есть выделение)
    selection = cmds.ls(selection=True)
    selected_cameras = []
    if selection:
        for obj in selection:
            # Проверяем, является ли объект камерой или имеет форму камеры
            shape = cmds.listRelatives(obj, shapes=True)
            if shape and cmds.nodeType(shape[0]) == "camera":
                selected_cameras.append(obj)
            elif cmds.nodeType(obj) == "camera":
                selected_cameras.append(obj)
    
    # Если есть выделенные камеры, проверяем их количество
    if selected_cameras:
        print(f"Выделено камер: {len(selected_cameras)}")
        # Проверяем что количество выделенных камер совпадает с общим количеством
        if len(selected_cameras) != len(all_cameras_before):
            print(f"ОШИБКА: Количество выделенных камер ({len(selected_cameras)}) не совпадает с ожидаемым ({len(all_cameras_before)})!")
            test_passed = False
    else:
        print("Выделенных камер нет, обрабатываем все камеры")
    
    # Запускаем основной скрипт
    print("\n=== Запуск organize_cameras ===")
    # Импортируем функцию из скрипта
    sys.path.insert(0, SCRIPT_DIR)
    from organize_cameras import organize_cameras
    organize_cameras()
    
    # Проверяем результат
    print("\n=== Проверка результата ===")
    
    # Проверяем группу
    if cmds.objExists("CAMERA"):
        children = cmds.listRelatives("CAMERA", children=True, fullPath=True)
        print(f"Группа 'CAMERA' существует, дети: {children}")
        
        # Проверяем что все камеры теперь в группе
        all_camera_transforms = []
        for cam_shape in cmds.ls(type="camera"):
            parent = cmds.listRelatives(cam_shape, parent=True, fullPath=True)
            if parent:
                all_camera_transforms.append(parent[0])
        
        print(f"Трансформы камер: {all_camera_transforms}")
        
        # Проверяем что каждая камера находится в группе CAMERA
        for cam_transform in all_camera_transforms:
            parent = cmds.listRelatives(cam_transform, parent=True, fullPath=True)
            if not parent or "CAMERA" not in parent[0]:
                print(f"ОШИБКА: Камера '{cam_transform}' не в группе CAMERA!")
                test_passed = False
    else:
        print("ОШИБКА: Группа 'CAMERA' НЕ найдена!")
        test_passed = False
    
    # Проверяем слой
    if cmds.objExists("_CAMERA_lr"):
        visibility = cmds.getAttr("_CAMERA_lr.visibility")
        members = cmds.editDisplayLayerMembers("_CAMERA_lr", query=True, fullNames=True)
        print(f"Слой '_CAMERA_lr' существует")
        print(f"  Видимость: {visibility} (0 = скрыт)")
        print(f"  Члены слоя: {members}")
        
        # Проверяем что слой невидим
        if visibility != 0:
            print("ОШИБКА: Слой должен быть невидимым!")
            test_passed = False
        
        # Проверяем что группа CAMERA в слое (проверяем по имени без пути)
        layer_members = [m.split("|")[-1] for m in members] if members else []
        if "CAMERA" not in layer_members:
            print("ОШИБКА: Группа CAMERA не в слое _CAMERA_lr!")
            test_passed = False
    else:
        print("ОШИБКА: Слой '_CAMERA_lr' НЕ найден!")
        test_passed = False
    
    # Финальный результат теста
    print("\n" + "=" * 50)
    if test_passed:
        print("ТЕСТ ПРОЙДЕН УСПЕШНО!")
    else:
        print("ТЕСТ ПРОВАЛЕН!")
        sys.exit(1)
    
    # Завершаем Maya standalone
    maya.standalone.uninitialize()
    print("=== Тест завершен ===")


if __name__ == "__main__":
    run_test()
