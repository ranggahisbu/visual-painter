import cv2
import numpy as np
from hand_detector import HandDetector
from drawing import DrawingManager

def main():
    # 1. Initialize camera
    # We try index 0. If it fails, try other standard camera indexes.
    cap = cv2.VideoCapture(0)
    
    # Try setting higher resolution for smoother and high-quality drawing
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("--- Virtual Painter Starting ---")
    print("Controls:")
    print("  - Index Finger UP: Drawing Mode")
    print("  - Index & Middle Finger UP: Selection/Hover Mode")
    print("  - Key '+' or '=': Increase Brush Size")
    print("  - Key '-' or '_': Decrease Brush Size")
    print("  - Key 'C': Clear Canvas")
    print("  - Key 'S': Save Painting (to drawings/)")
    print("  - Key 'ESC': Exit Application")

    # 2. Instantiate HandDetector and DrawingManager
    detector = HandDetector(max_hands=1, detection_con=0.8, track_con=0.6)
    drawing_manager = DrawingManager()

    # Read first frame to initialize canvas shape dynamically
    success, frame = cap.read()
    if success:
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        drawing_manager.init_canvas(w, h)
    else:
        # Fallback if first read fails
        drawing_manager.init_canvas(1280, 720)

    # Initial state
    current_mode = "Selecting"

    while True:
        success, img = cap.read()
        if not success:
            print("Error: Failed to read from webcam.")
            break

        # Flip frame horizontally to give a natural mirror reflection
        img = cv2.flip(img, 1)

        # Detect hands and landmarks
        img = detector.find_hands(img, draw=True)
        lm_list, handedness = detector.find_position(img, draw=False)

        if len(lm_list) != 0:
            # Tip of Index finger (8)
            x1, y1 = lm_list[8][1], lm_list[8][2]
            # Tip of Middle finger (12)
            x2, y2 = lm_list[12][1], lm_list[12][2]

            # Get list of raised fingers [thumb, index, middle, ring, pinky]
            fingers = detector.fingers_up()

            # --- State 1: Selection Mode ---
            # Both index and middle fingers are UP
            if fingers[1] == 1 and fingers[2] == 1:
                current_mode = "Selecting"
                
                # Reset previous drawing point to avoid joining disconnected strokes
                drawing_manager.xp, drawing_manager.yp = 0, 0

                # Render hover selector (filled circle between index and middle fingers)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                cv2.circle(img, (cx, cy), 15, (0, 255, 255), cv2.FILLED)
                cv2.circle(img, (cx, cy), 15, (255, 255, 255), 2, cv2.LINE_AA)

                # Check if hover is in the toolbar area (top 100px)
                if cy < 100:
                    drawing_manager.select_tool(cx)

            # --- State 2: Drawing Mode ---
            # Index finger is UP, Middle finger is DOWN
            elif fingers[1] == 1 and fingers[2] == 0:
                current_mode = "Drawing"
                
                # Render draw cursor at index finger tip showing color and size preview
                cursor_color = drawing_manager.colors.get(drawing_manager.active_tool, (180, 180, 180))
                cursor_radius = max(6, drawing_manager.brush_size // 2)
                
                # If eraser, show a clear pink/grey ring indicating eraser scope
                if drawing_manager.active_tool == "Eraser":
                    cv2.circle(img, (x1, y1), drawing_manager.brush_size, (230, 180, 255), 2, cv2.LINE_AA)
                else:
                    cv2.circle(img, (x1, y1), cursor_radius, cursor_color, cv2.FILLED)
                    cv2.circle(img, (x1, y1), cursor_radius, (255, 255, 255), 1, cv2.LINE_AA)

                # Draw on the canvas
                drawing_manager.draw_on_canvas(x1, y1)

            # --- State 3: Any Other State (fingers closed/resting) ---
            else:
                # Reset drawing pointer so no accidental lines are drawn
                drawing_manager.xp, drawing_manager.yp = 0, 0

        else:
            # If hand is not in frame, reset drawing pointer
            drawing_manager.xp, drawing_manager.yp = 0, 0

        # Draw toolbar buttons at the top of the webcam feed
        drawing_manager.draw_toolbar(img)

        # Draw status panel at the bottom of the webcam feed
        drawing_manager.draw_status(img, current_mode)

        # Blend the webcam frame with the canvas drawings
        final_img = drawing_manager.combine_canvas(img)

        # Display window
        cv2.imshow("Virtual Painter", final_img)

        # 3. Handle keyboard inputs
        key = cv2.waitKey(1) & 0xFF
        
        # ESC to exit
        if key == 27:
            print("Exiting application...")
            break
        
        # Increase brush size ('+' or '=')
        elif key in [ord('+'), ord('=')]:
            drawing_manager.brush_size = min(100, drawing_manager.brush_size + 2)
            drawing_manager.show_feedback(f"Size: {drawing_manager.brush_size}px")
            
        # Decrease brush size ('-' or '_')
        elif key in [ord('-'), ord('_')]:
            drawing_manager.brush_size = max(5, drawing_manager.brush_size - 2)
            drawing_manager.show_feedback(f"Size: {drawing_manager.brush_size}px")
            
        # Clear canvas ('C' or 'c')
        elif key in [ord('c'), ord('C')]:
            drawing_manager.clear_canvas()
            
        # Save canvas ('S' or 's')
        elif key in [ord('s'), ord('S')]:
            saved_path = drawing_manager.save_drawing()
            if saved_path:
                print(f"Canvas saved successfully to: {saved_path}")

    # Clean up
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
