from PIL import Image, ImageDraw, ImageFont

# Create a blank canvas with white background (1170x2532, RGB mode) - iPhone style
canvas_width = 1170
canvas_height = 2532
background_color = (255, 255, 255)  # white

image = Image.new("RGB", (canvas_width, canvas_height), background_color)

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 120)
except Exception:
    font = ImageFont.load_default()

try:
    small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
except Exception:
    small_font = ImageFont.load_default()

try:
    tiny_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
except Exception:
    tiny_font = ImageFont.load_default()

draw = ImageDraw.Draw(image)

# ========== STATUS BAR ==========
# "3:07 AM" large in center at top
status_text = "3:07 AM"
status_bbox = draw.textbbox((0, 0), status_text, font=font)
status_width = status_bbox[2] - status_bbox[0]
status_height = status_bbox[3] - status_bbox[1]
status_x = (canvas_width - status_width) // 2
status_y = 40
draw.text((status_x, status_y), status_text, fill=(0, 0, 0), font=font)

# Small date above status
date_text = "Dec 1"
date_bbox = draw.textbbox((0, 0), date_text, font=small_font)
date_width = date_bbox[2] - date_bbox[0]
date_height = date_bbox[3] - date_bbox[1]
date_x = (canvas_width - date_width) // 2
date_y = status_y - date_height - 4
draw.text((date_x, date_y), date_text, fill=(100, 100, 100), font=small_font)

# Status bar text height for margin calculations
status_text_h = status_bbox[3] - status_bbox[1]

# Minimum left margin for bar chart labels (prevents labels going off-canvas)
min_left_margin = 30

# Signal/wifi/battery icons on right top - geometric simple icons
# Signal icon
signal_x = canvas_width - 120
signal_y = 40
# Draw signal bars (3 bars decreasing)
for i in range(3):
    bar_y = signal_y + 10 + i * 8
    draw.rectangle([signal_x + 5, bar_y, signal_x + 25, bar_y + 6], fill=(0, 0, 0))

# WiFi icon (simple arcs/bars)
wifi_x = canvas_width - 70
wifi_y = 42
# Simplified wifi signal bars
for i in range(2):
    draw.rectangle([wifi_x + i * 18, wifi_y, wifi_x + 15 + i * 18, wifi_y + 6], fill=(0, 0, 0))

# Battery icon - 4%
battery_x = canvas_width - 20
battery_y = 35
# Battery outline
draw.rectangle([battery_x - 15, battery_y, battery_x + 15, battery_y + 8], outline=(0, 0, 0), width=2)
# Battery fill (4% - very small)
fill_width = 4
draw.rectangle([battery_x - 15, battery_y, battery_x - 15 + fill_width, battery_y + 8], fill=(0, 0, 0))

# ========== HEADER ==========
# "Screen Time" small gray text - positioned below status bar with margin
header_label = "Screen Time"
header_bbox = draw.textbbox((0, 0), header_label, font=small_font)
header_width = header_bbox[2] - header_bbox[0]
header_height = header_bbox[3] - header_bbox[1]
header_x = (canvas_width - header_width) // 2
# Move below status bar with adequate margin: status at y=40, status height ~120,
# so start below at ~170 with margin to prevent touching status bar
header_margin = 24
header_y = status_y + status_text_h + header_margin
draw.text((header_x, header_y), header_label, fill=(150, 150, 150), font=small_font)

# "Weekly Report — a new personal record." large title - below header with margin
title_text = "Weekly Report — a new personal record."
title_bbox = draw.textbbox((0, 0), title_text, font=font)
title_width = title_bbox[2] - title_bbox[0]
title_height = title_bbox[3] - title_bbox[1]

# Reduce font size if title is too wide for the 1170px canvas
if title_width > canvas_width - 80:  # leave some margin on sides
    # Try smaller font sizes
    for smaller_font_size in [90, 72, 56, 40]:
        try:
            title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", smaller_font_size)
        except Exception:
            title_font = ImageFont.load_default()
        title_bbox_new = draw.textbbox((0, 0), title_text, font=title_font)
        title_width_new = title_bbox_new[2] - title_bbox_new[0]
        if title_width_new <= canvas_width - 80:
            font = title_font  # reassign font for subsequent use
            break
    else:
        # Still too wide, use smallest available
        font = ImageFont.load_default()
        title_font = font
else:
    title_font = font

title_x = (canvas_width - title_width) // 2
# Title below header with adequate margin (24px) to prevent touching header
title_margin = 24
title_y = header_y + header_height + title_margin
draw.text((title_x, title_y), title_text, fill=(0, 0, 0), font=font)

# ========== HORIZONTAL BAR CHART ==========
bar_data = [
    ("Settings", "41h 12m", (66, 135, 233)),
    ("Calculator", "9h 03m", (251, 144, 235)),
    ("Notes", "6h 40m", (152, 251, 152)),
    ("Photos", "3h 21m", (251, 191, 101)),
    ("App Store", "2h 58m", (182, 121, 235)),
]

bar_y_start = title_y + title_height + 40
bar_height = 50
bar_padding = 15
bar_max_width = 400
total_duration_minutes = 0

for i, (label, duration_str, color) in enumerate(bar_data):
    bar_y = bar_y_start + i * (bar_height + bar_padding)
    
    # Parse duration to minutes
    parts = duration_str.split('h')
    hours = int(parts[0])
    minutes = int(parts[1].replace('m', '')) if 'm' in duration_str else 0
    duration_min = hours * 60 + minutes
    total_duration_minutes += duration_min
    
    # Calculate bar width proportionally (max at 41h 12m = 41*60+12 = 2472 min)
    bar_width = int((duration_min / 2472) * bar_max_width)
    
    # Clamp minimum width
    bar_width = max(bar_width, 50)
    
    # Bar position - rounded rectangle
    bar_x = 80  # increased from 100 with left margin
    bar_x2 = bar_x + bar_width
    bar_y2 = bar_y + bar_height
    
    # Draw rounded rectangle bar (approximated with rectangles and ellipses)
    # Background blank area first
    draw.rectangle([bar_x, bar_y, bar_x + bar_max_width, bar_y2], fill=(240, 240, 240))
    
    # Draw the filled portion with rounded corners
    # Top fill bar
    draw.rectangle([bar_x + 5, bar_y + 5, bar_x2 - 5, bar_y + bar_height - 5], fill=color)
    # Bottom fill bar  
    draw.rectangle([bar_x + 5, bar_y2 - bar_height + 5, bar_x2 - 5, bar_y2 - 5], fill=color)
    # Left rounded part (ellipse approximation)
    center_y = (bar_y + bar_y2) // 2
    draw.ellipse([bar_x + 5, center_y - 8, bar_x + 5 + 16, center_y + 8], fill=color)
    draw.ellipse([bar_x2 - 5 - 16, center_y - 8, bar_x2 - 5, center_y + 8], fill=color)
    
    # Label on the left
    label_bbox = draw.textbbox((0, 0), label, font=small_font)
    label_width = label_bbox[2] - label_bbox[0]
    # Ensure minimum left margin so label doesn't go off-canvas
    label_x = max(bar_x - label_width - min_left_margin, min_left_margin)
    label_y = bar_y + (bar_height - label_bbox[3] + label_bbox[1]) // 2
    draw.text((label_x, label_y), label, fill=(0, 0, 0), font=small_font)
    
    # Duration on the right
    duration_bbox = draw.textbbox((0, 0), duration_str, font=small_font)
    duration_width = duration_bbox[2] - duration_bbox[0]
    duration_x = bar_x2 + 10
    duration_y = bar_y + (bar_height - duration_bbox[3] + duration_bbox[1]) // 2
    draw.text((duration_x, duration_y), duration_str, fill=(0, 0, 0), font=small_font)

# ========== 3 CAPTIONS BELOW CHART ==========
captions = [
    "Settings: still not sure which setting I changed",
    "Calculator: re-checked every answer 214 times",
    "Notes: 17 notes, all untitled, all empty",
]

for i, caption in enumerate(captions):
    cap_y = bar_y_start + 5 * (bar_height + bar_padding) + 20 + i * 28
    # Trim caption if too wide
    cap_bbox = draw.textbbox((0, 0), caption, font=tiny_font)
    cap_width = cap_bbox[2] - cap_bbox[0]
    cap_x = (canvas_width - cap_width) // 2
    draw.text((cap_x, cap_y), caption, fill=(180, 180, 180), font=tiny_font)

# ========== FOOTER PILL/BADGE ==========
footer_text = "You spent more time deciding than doing"
footer_bbox = draw.textbbox((0, 0), footer_text, font=small_font)
footer_width = footer_bbox[2] - footer_bbox[0]
footer_height = footer_bbox[3] - footer_bbox[1]
footer_x = (canvas_width - footer_width) // 2
footer_y = canvas_height - footer_height - 40
# Draw pill background
pill_padding_x = 30
pill_padding_y = 12
draw.rounded_rectangle(
    [footer_x - pill_padding_x, footer_y - pill_padding_y, 
     footer_x + footer_width + pill_padding_x, footer_y + footer_height + pill_padding_y],
    radius=20, fill=(255, 200, 200)
)
draw.text((footer_x, footer_y), footer_text, fill=(180, 0, 0), font=small_font)

# ========== SAVE ==========
image.save("screenshot.png")
print("screenshot.png has been created successfully.")