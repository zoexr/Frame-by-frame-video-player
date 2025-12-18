import cv2
import os
import sys


def frame_by_frame_player(video_path, start_time_sec=0):
    """
    逐帧播放视频，可从指定时间开始

    参数:
        video_path: 视频文件路径
        start_time_sec: 开始播放的时间点（秒）
    """
    # 打开视频文件
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"无法打开视频文件: {video_path}")


    # 获取视频基本信息
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps

    print(f"视频信息: {os.path.basename(video_path)}")
    print(f"分辨率: {int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))}x{int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}")
    print(f"帧率: {fps:.2f} FPS")
    print(f"总帧数: {total_frames}")
    print(f"总时长: {duration:.2f} 秒")

    # 跳转到指定时间点
    start_frame = int(start_time_sec * fps)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    current_frame = start_frame
    paused = False

    print("\n控制说明:")
    print("空格键: 播放/暂停")
    print("→ 键: 下一帧")
    print("← 键: 上一帧")
    print("↑ 键: 前进10帧")
    print("↓ 键: 后退10帧")
    print("数字键1-9: 跳转到10%-90%的位置")

    print("G键: 输入时间跳转")
    print("Q键或ESC: 退出")

    while True:
        if not paused:
            ret, frame = cap.read()
            current_frame += 1
        else:
            ret, frame = cap.read()
            if ret:
                current_frame += 1

        if not ret:
            print("已到达视频末尾")
            paused = True
            cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame - 1)
            ret, frame = cap.read()
            if not ret:
                break

        # 在画面上添加信息
        current_time = current_frame / fps
        progress = current_frame / total_frames

        info_text = f"帧: {current_frame}/{total_frames} 时间: {current_time:.2f}s ({progress * 100:.1f}%)"
        if paused:
            info_text += " [暂停]"

        cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # 显示帧
        cv2.imshow('逐帧播放器', frame)

        # 键盘控制
        key = cv2.waitKeyEx(0 if paused else int(1000/fps))
        ccb={2424832:-1,2490368:-10,2555904:1,2621440:10}
        def check_video(key):
            if key in [2424832,2490368,2555904,2621440]:
                nonlocal current_frame
                current_frame += ccb[key]-1
                cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
                new_frame = current_frame
                run=True
            else:
                run=False
        check_video(key)


        if key == ord(' ') or key == ord('p'):  # 空格键或P键: 播放/暂停
            paused = not paused
        elif key == ord('q') or key == 27:  # Q键或ESC: 退出
            break

        elif 49 <= key <= 57:  # 数字键1-9: 跳转到10%-90%
            percentage = (key - 48) * 0.1  # 1->0.1, 2->0.2, ..., 9->0.9
            target_frame = int(total_frames * percentage)
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
            current_frame = target_frame
            paused = True
            print(f"跳转到 {percentage * 100:.0f}% 位置")

        elif key == ord('g'):  # G键: 输入时间跳转
            time_str = input("请输入要跳转的时间(秒): ")
            try:
                target_time = float(time_str)
                target_frame = int(target_time * fps)
                if 0 <= target_frame < total_frames:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
                    current_frame = target_frame
                    paused = True
                    print(f"跳转到 {target_time} 秒")
                else:
                    print("时间超出范围")
            except ValueError:
                print("无效的时间格式")

    # 释放资源
    cap.release()
    cv2.destroyAllWindows()




if __name__ == "__main__":
    # 检查命令行参数数量
    # sys.argv[0] 是程序名本身
    # sys.argv[1] 是视频路径 (必需)
    # sys.argv[2] 是开始时间 (可选)

    if len(sys.argv) < 2:
        print("--------------------------------------------------")
        print("错误：请提供视频文件路径。")
        print("使用方法一 (命令行): python player.py <视频文件路径> [开始时间(秒)]")
        print("使用方法二 (拖放): 将视频文件拖动到生成的 player.exe 上运行。")
        print("--------------------------------------------------")
        sys.exit(1) # 退出程序

    video_path = sys.argv[1]
    start_time = 0.0

    # 处理可选的开始时间 (如果用户提供了第二个参数)
    if len(sys.argv) > 2:
        try:
            # 尝试将第二个参数转换为浮点数
            start_time = float(sys.argv[2])
        except ValueError:
            print(f"警告：开始时间 '{sys.argv[2]}' 无效，已使用默认时间 0 秒。")
            start_time = 0.0

    # 检查文件是否存在
    if not os.path.exists(video_path):
        print(f"错误：找不到文件 '{video_path}'。请检查路径是否正确。")
        sys.exit(1)

    # 启动播放器
    frame_by_frame_player(video_path, start_time)