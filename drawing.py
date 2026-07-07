import cv2
import numpy as np
import os
import time

class DrawingManager:
    """
    Manages the canvas drawing state, overlays, UI elements, and file operations.
    """
    def __init__(self):
        # Color definitions (BGR format)
        self.colors = {
            "Red": (0, 0, 255),
            "Green": (0, 255, 0),
            "Blue": (255, 0, 0),
            "Black": (0, 0, 0)
        }
        self.active_tool = "Red"  # Options: Red, Green, Blue, Black, Eraser
        self.brush_size = 15
        
        self.canvas = None
        self.mask = None
        self.width = 0
        self.height = 0
        
        # Keep track of last drawn position
        self.xp, self.yp = 0, 0
        
        # Message overlay timing (e.g. for "Canvas Cleared" or "Saved!")
        self.feedback_msg = ""
        self.feedback_time = 0

    def init_canvas(self, width, height):
        """
        Initialize drawing canvas and mask with the dimensions of the frame.
        """
        self.width = width
        self.height = height
        # Canvas holds the colors of drawn strokes (black background)
        self.canvas = np.zeros((height, width, 3), dtype=np.uint8)
        # Mask holds binary drawing footprint (255 = drawn, 0 = background/erased)
        self.mask = np.zeros((height, width), dtype=np.uint8)

    def draw_centered_text(self, img, text, x_center, y_center, font_scale=0.55, color=(255, 255, 255), thickness=2):
        """
        Helper to draw perfectly centered text on an image.
        """
        font = cv2.FONT_HERSHEY_SIMPLEX
        text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
        text_w, text_h = text_size[0], text_size[1]
        text_x = x_center - text_w // 2
        text_y = y_center + text_h // 2
        cv2.putText(img, text, (text_x, text_y), font, font_scale, color, thickness, cv2.LINE_AA)

    def draw_toolbar(self, img):
        """
        Renders the modern top toolbar with glassmorphism styling and buttons.
        """
        if self.width == 0:
            return
        
        slot_w = self.width // 6
        toolbar_h = 100

        # Create glassmorphism toolbar background
        overlay = img.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, toolbar_h), (40, 40, 40), cv2.FILLED)
        cv2.addWeighted(overlay, 0.75, img, 0.25, 0, img)
        
        # Bottom border of the toolbar
        cv2.line(img, (0, toolbar_h), (self.width, toolbar_h), (80, 80, 80), 2, cv2.LINE_AA)

        # Draw buttons
        # 1. RED
        cv2.rectangle(img, (slot_w * 0 + 20, 20), (slot_w * 1 - 20, 80), (0, 0, 255), cv2.FILLED)
        self.draw_centered_text(img, "RED", slot_w * 0 + slot_w // 2, 50, color=(255, 255, 255))

        # 2. GREEN
        cv2.rectangle(img, (slot_w * 1 + 20, 20), (slot_w * 2 - 20, 80), (0, 255, 0), cv2.FILLED)
        self.draw_centered_text(img, "GREEN", slot_w * 1 + slot_w // 2, 50, color=(0, 0, 0))

        # 3. BLUE
        cv2.rectangle(img, (slot_w * 2 + 20, 20), (slot_w * 3 - 20, 80), (255, 0, 0), cv2.FILLED)
        self.draw_centered_text(img, "BLUE", slot_w * 2 + slot_w // 2, 50, color=(255, 255, 255))

        # 4. BLACK
        cv2.rectangle(img, (slot_w * 3 + 20, 20), (slot_w * 4 - 20, 80), (0, 0, 0), cv2.FILLED)
        cv2.rectangle(img, (slot_w * 3 + 20, 20), (slot_w * 4 - 20, 80), (255, 255, 255), 2, cv2.LINE_AA)
        self.draw_centered_text(img, "BLACK", slot_w * 3 + slot_w // 2, 50, color=(255, 255, 255))

        # 5. ERASER (Pink/light blue outline)
        cv2.rectangle(img, (slot_w * 4 + 20, 20), (slot_w * 5 - 20, 80), (230, 180, 255), cv2.FILLED)
        self.draw_centered_text(img, "ERASER", slot_w * 4 + slot_w // 2, 50, color=(0, 0, 0))

        # 6. CLEAR CANVAS
        cv2.rectangle(img, (slot_w * 5 + 20, 20), (slot_w * 6 - 20, 80), (80, 80, 240), cv2.FILLED)
        self.draw_centered_text(img, "CLEAR", slot_w * 5 + slot_w // 2, 50, color=(255, 255, 255))

        # Draw highlight border around active tool
        tool_to_idx = {"Red": 0, "Green": 1, "Blue": 2, "Black": 3, "Eraser": 4}
        if self.active_tool in tool_to_idx:
            idx = tool_to_idx[self.active_tool]
            # Draw beautiful border around active tool
            cv2.rectangle(img, (slot_w * idx + 10, 10), (slot_w * (idx + 1) - 10, 90), (0, 255, 255), 3, cv2.LINE_AA)

    def draw_status(self, img, mode):
        """
        Renders a floating transparent status box showing active tool, brush size, and mode.
        """
        if self.width == 0:
            return

        box_x1, box_y1 = 20, self.height - 90
        box_x2, box_y2 = 380, self.height - 20

        # Draw background container
        overlay = img.copy()
        cv2.rectangle(overlay, (box_x1, box_y1), (box_x2, box_y2), (30, 30, 30), cv2.FILLED)
        cv2.addWeighted(overlay, 0.7, img, 0.3, 0, img)
        # Draw border
        cv2.rectangle(img, (box_x1, box_y1), (box_x2, box_y2), (80, 80, 80), 1, cv2.LINE_AA)

        # 1. Mode Text
        if mode == "Drawing":
            cv2.putText(img, "STATUS: DRAWING", (35, self.height - 65), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2, cv2.LINE_AA)
        else:
            cv2.putText(img, "STATUS: SELECTING", (35, self.height - 65), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 180, 0), 2, cv2.LINE_AA)

        # 2. Brush Size text
        cv2.putText(img, f"Brush Size: {self.brush_size} px", (35, self.height - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)

        # 3. Active Color visual indicator
        cv2.putText(img, "Color:", (260, self.height - 52), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA)
        indicator_color = (180, 180, 180) # Grey default for eraser
        if self.active_tool == "Eraser":
            # Draw eraser visual (pink circle)
            cv2.circle(img, (330, self.height - 55), 12, (230, 180, 255), cv2.FILLED)
            cv2.circle(img, (330, self.height - 55), 12, (255, 255, 255), 1, cv2.LINE_AA)
        else:
            indicator_color = self.colors.get(self.active_tool, (255, 255, 255))
            cv2.circle(img, (330, self.height - 55), 12, indicator_color, cv2.FILLED)
            cv2.circle(img, (330, self.height - 55), 12, (255, 255, 255), 1, cv2.LINE_AA)

        # Draw temporary visual feedback text on screen if active
        if self.feedback_msg and (time.time() - self.feedback_time < 2.0):
            cv2.rectangle(img, (self.width // 2 - 180, self.height // 2 - 25), 
                          (self.width // 2 + 180, self.height // 2 + 25), (10, 10, 10), cv2.FILLED)
            cv2.rectangle(img, (self.width // 2 - 180, self.height // 2 - 25), 
                          (self.width // 2 + 180, self.height // 2 + 25), (0, 255, 255), 2, cv2.LINE_AA)
            self.draw_centered_text(img, self.feedback_msg, self.width // 2, self.height // 2, 
                                    font_scale=0.6, color=(0, 255, 255), thickness=2)

    def draw_on_canvas(self, xc, yc):
        """
        Draw lines and brush circles on the canvas and update the mask.
        """
        # If last position is unset (0, 0), set it to current position
        if self.xp == 0 and self.yp == 0:
            self.xp, self.yp = xc, yc

        # Prevent drawing on top of the toolbar region
        if yc <= 100:
            self.xp, self.yp = xc, yc
            return

        if self.active_tool == "Eraser":
            thickness = self.brush_size * 2
            # Clear drawing color on canvas (draw black)
            cv2.line(self.canvas, (self.xp, self.yp), (xc, yc), (0, 0, 0), thickness)
            cv2.circle(self.canvas, (xc, yc), thickness // 2, (0, 0, 0), cv2.FILLED)
            # Clear drawing footprint on mask (draw 0)
            cv2.line(self.mask, (self.xp, self.yp), (xc, yc), 0, thickness)
            cv2.circle(self.mask, (xc, yc), thickness // 2, 0, cv2.FILLED)
        else:
            thickness = self.brush_size
            color = self.colors.get(self.active_tool, (0, 0, 255))
            # Draw color on canvas
            cv2.line(self.canvas, (self.xp, self.yp), (xc, yc), color, thickness)
            cv2.circle(self.canvas, (xc, yc), thickness // 2, color, cv2.FILLED)
            # Register footprint on mask (draw 255)
            cv2.line(self.mask, (self.xp, self.yp), (xc, yc), 255, thickness)
            cv2.circle(self.mask, (xc, yc), thickness // 2, 255, cv2.FILLED)

        # Update previous position coordinates
        self.xp, self.yp = xc, yc

    def combine_canvas(self, img):
        """
        Combines the camera frame with the canvas drawing.
        Uses the drawing mask to create a natural transparent overlay.
        """
        if self.canvas is None:
            return img

        # 1. Invert the drawing mask
        mask_inv = cv2.bitwise_not(self.mask)
        
        # 2. Black out the drawn pixels in the webcam feed
        img_bg = cv2.bitwise_and(img, img, mask=mask_inv)
        
        # 3. Extract the drawn pixels from the canvas
        canvas_fg = cv2.bitwise_and(self.canvas, self.canvas, mask=self.mask)
        
        # 4. Merge them together
        result = cv2.add(img_bg, canvas_fg)
        return result

    def clear_canvas(self):
        """
        Resets the canvas and mask to empty state.
        """
        if self.canvas is not None:
            self.canvas.fill(0)
            self.mask.fill(0)
            self.show_feedback("Canvas Cleared")

    def show_feedback(self, text):
        """
        Sets a visual text message to display on the screen overlay.
        """
        self.feedback_msg = text
        self.feedback_time = time.time()

    def select_tool(self, x_pos):
        """
        Handles toolbar click detection based on finger x position.
        """
        slot_w = self.width // 6
        idx = x_pos // slot_w
        
        if idx == 0:
            if self.active_tool != "Red":
                self.active_tool = "Red"
                self.show_feedback("Color: Red")
        elif idx == 1:
            if self.active_tool != "Green":
                self.active_tool = "Green"
                self.show_feedback("Color: Green")
        elif idx == 2:
            if self.active_tool != "Blue":
                self.active_tool = "Blue"
                self.show_feedback("Color: Blue")
        elif idx == 3:
            if self.active_tool != "Black":
                self.active_tool = "Black"
                self.show_feedback("Color: Black")
        elif idx == 4:
            if self.active_tool != "Eraser":
                self.active_tool = "Eraser"
                self.show_feedback("Eraser Activated")
        elif idx == 5:
            self.clear_canvas()

    def save_drawing(self, folder="drawings"):
        """
        Saves the drawn canvas on a clean white background.
        Returns the saved path.
        """
        if self.canvas is None:
            return None
        
        # Create output directory if it doesn't exist
        os.makedirs(folder, exist_ok=True)
        
        # Create a solid white background image
        saved_img = np.ones_like(self.canvas) * 255
        
        # Overlay the canvas lines on the white background using the mask
        idx = (self.mask == 255)
        saved_img[idx] = self.canvas[idx]
        
        # Construct filename with timestamp
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"drawing_{timestamp}.png"
        filepath = os.path.join(folder, filename)
        
        # Write to file
        success = cv2.imwrite(filepath, saved_img)
        if success:
            self.show_feedback(f"Saved: {filename}")
            return filepath
        return None
