# -*- coding: utf-8 -*-
import maya.cmds as cmds


def organize_cameras():
    """
    Скрипт организует камеры в сцене:
    1. Находит все камеры
    2. Создает группу "CAMERA" и помещает их внутрь
    3. Создает слой "_CAMERA_lr" и добавляет группу
    4. Делает слой невидимым
    """
    # 1. Находим все камеры в сцене
    cameras = cmds.ls(type="camera")
    
    if not cameras:
        cmds.warning("Камеры в сцене не найдены")
        return
    
    # Получаем трансформ-ноды всех камер
    camera_transforms = []
    for cam_shape in cameras:
        # Получаем родительский трансформ
        transform = cmds.listRelatives(cam_shape, parent=True, fullPath=True)
        if transform:
            camera_transforms.append(transform[0])
    
    if not camera_transforms:
        cmds.warning("Камеры в сцене не найдены")
        return
    
    # 2. Создаем группу "CAMERA"
    group_name = "CAMERA"
    if cmds.objExists(group_name):
        cmds.warning(f"Группа '{group_name}' уже существует")
    else:
        group_name = cmds.group(empty=True, name=group_name)
    
    # Перемещаем камеры в группу
    for cam_transform in camera_transforms:
        cmds.parent(cam_transform, group_name)
    
    # 3. Создаем слой "_CAMERA_lr" и добавляем группу
    layer_name = "_CAMERA_lr"
    if cmds.objExists(layer_name):
        cmds.warning(f"Слой '{layer_name}' уже существует")
        # Добавляем группу в существующий слой
        cmds.editDisplayLayerMembers(layer_name, group_name)
    else:
        # Создаем новый слой и добавляем группу
        layer_id = cmds.createDisplayLayer(name=layer_name, empty=True)
        cmds.editDisplayLayerMembers(layer_id, group_name)
    
    # 4. Делаем слой невидимым
    cmds.setAttr(f"{layer_name}.visibility", 0)
    
    print(f"Готово! Камеры организованы в группу '{group_name}' внутри слоя '{layer_name}'")


if __name__ == "__main__":
    organize_cameras()
