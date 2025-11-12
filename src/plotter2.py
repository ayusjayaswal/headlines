import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

major_events = [
    ('2001-09-11', '1. 9/11 Attacks', 'red', 0.95),
    ('2001-12-13', '2. Parliament Attack', 'red', 0.90),
    ('2002-02-27', '3. Gujarat Riots', 'red', 0.85),
    ('2002-09-24', '4. Akshardham Attack', 'red', 0.80),
    ('2004-05-13', '5. UPA Victory', 'green', 0.95),
    ('2004-12-26', '6. Indian Ocean Tsunami', 'red', 0.90),
    ('2006-07-11', '7. Mumbai Train Blasts', 'red', 0.85),
    ('2008-09-15', '8. Lehman Collapse', 'orange', 0.80),
    ('2008-11-26', '9. Mumbai 26/11', 'red', 0.95),
    ('2011-08-16', '10. Anna Hazare Movement', 'blue', 0.90),
    ('2012-12-16', '11. Nirbhaya Case', 'red', 0.85),
    ('2013-02-21', '12. Hyderabad Blasts', 'red', 0.80),
    ('2014-05-16', '13. Modi Election', 'green', 0.95),
    ('2016-09-18', '14. Uri Attack', 'red', 0.90),
    ('2016-11-08', '15. Demonetization', 'orange', 0.85),
    ('2017-08-25', '16. Ram Rahim Verdict', 'orange', 0.80),
    ('2019-02-14', '17. Pulwama Attack', 'red', 0.95),
    ('2019-05-23', '18. Modi Re-elected', 'green', 0.90),
    ('2019-08-05', '19. Article 370 Abrogated', 'blue', 0.85),
    ('2020-03-25', '20. COVID Lockdown', 'red', 0.80),
    ('2021-04-01', '21. COVID 2nd Wave', 'red', 0.95),
    ('2021-09-08', '22. Farmers Protest Peak', 'orange', 0.90),
]

monthly_df = pd.read_csv('../analysis/monthly.csv')
monthly_df['period'] = pd.to_datetime(monthly_df['period'])

emotion_colors = {
}

emotions = ['trust', 'surprise', 'negative', 'joy', 'anticipation', 
            'sadness', 'positive', 'disgust', 'anger', 'fear']

Path('../graphs').mkdir(parents=True, exist_ok=True)

print("Creating enhanced emotions timeline with clear event banners...")

fig, ax = plt.subplots(figsize=(24, 12))

ax.plot(monthly_df['period'], monthly_df['fear'], 
        label='Fear', color=emotion_colors['fear'], linewidth=3, alpha=0.95)
ax.plot(monthly_df['period'], monthly_df['anger'], 
        label='Anger', color=emotion_colors['anger'], linewidth=3, alpha=0.95)
ax.plot(monthly_df['period'], monthly_df['joy'], 
        label='Joy', color=emotion_colors['joy'], linewidth=3, alpha=0.95)
ax.plot(monthly_df['period'], monthly_df['trust'], 
        label='Trust', color=emotion_colors['trust'], linewidth=3, alpha=0.95)

y_max = max(monthly_df[['fear', 'anger', 'joy', 'trust']].max())
y_min = min(monthly_df[['fear', 'anger', 'joy', 'trust']].min())
y_range = y_max - y_min

ax.set_ylim(y_min - y_range*0.05, y_max + y_range*0.45)


for idx, (date_str, event_name, color, _) in enumerate(major_events):
    try:
        event_date = pd.to_datetime(date_str)
        if event_date >= monthly_df['period'].min() and event_date <= monthly_df['period'].max():
            ax.axvline(x=event_date, color=color, linestyle='--', linewidth=2, alpha=0.7)
            
            banner_offset = (idx % 3) * (y_range * 0.12)
            banner_y = banner_y_position + banner_offset
            
            ax.text(event_date, banner_y, event_name, 
                   rotation=0, va='bottom', ha='center', fontsize=9, fontweight='bold', 
                   color='white',
                   bbox=dict(boxstyle='round,pad=0.6', facecolor=color, alpha=0.95, 
                            edgecolor='black', linewidth=1.5))
    except Exception as e:
        print(f"Error plotting event {event_name}: {e}")
        pass

ax.set_xlabel('Time Period', fontsize=13, fontweight='bold')
ax.set_ylabel('Percentage (%)', fontsize=13, fontweight='bold')
ax.set_title('Key Emotions Timeline with Major Historical Events (India 2001-2022)', 
             fontsize=16, fontweight='bold', pad=30)
ax.legend(loc='upper left', fontsize=12, frameon=True, shadow=True)
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('../graphs/emotions_timeline_events_enhanced.png', dpi=300, bbox_inches='tight')
plt.close()

print("✓ Created emotions_timeline_events_enhanced.png")

print("Creating individual emotion charts with numbered events and legend...")

fig = plt.figure(figsize=(26, 20))
gs = fig.add_gridspec(6, 3, hspace=0.5, wspace=0.4, width_ratios=[1, 1, 0.5])

all_metrics = emotions + ['optimistic', 'pessimistic']

for idx, metric in enumerate(all_metrics):
    ax = fig.add_subplot(gs[idx // 2, idx % 2])
    
    line = ax.plot(monthly_df['period'], monthly_df[metric], 
                   color=colors_all[metric], linewidth=2.5, alpha=0.9)[0]
    ax.fill_between(monthly_df['period'], monthly_df[metric], 
                    alpha=0.3, color=colors_all[metric])
    
    y_max = monthly_df[metric].max()
    y_min = monthly_df[metric].min()
    y_range = y_max - y_min
    
    event_positions = []
    
    for event_idx, (date_str, event_name, color, _) in enumerate(major_events):
        try:
            event_date = pd.to_datetime(date_str)
            if event_date >= monthly_df['period'].min() and event_date <= monthly_df['period'].max():
                ax.axvline(x=event_date, color=color, linestyle='--', linewidth=1.5, alpha=0.6)
                
                event_number = event_name.split('.')[0]
                
                vertical_level = 0
                for prev_date, prev_level in event_positions:
                    days_diff = abs((event_date - prev_date).days)
                    if days_diff < min_distance_days:
                
                y_offset = y_range * 0.05 + (vertical_level * y_range * 0.04)
                
                ax.text(event_date, y_max + y_offset, event_number,
                       ha='center', va='bottom', fontsize=8, fontweight='bold',
                       color=color,
                       bbox=dict(boxstyle='circle,pad=0.3', facecolor='white', 
                                edgecolor=color, linewidth=1.5, alpha=0.9))
                
                event_positions.append((event_date, vertical_level))
        except Exception as e:
            pass
    
    ax.set_title(f'{metric.capitalize()}', 
                fontsize=12, fontweight='bold')
    ax.set_ylabel('Percentage (%)', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.tick_params(axis='x', rotation=45, labelsize=8)
    
    if metric in ['optimistic', 'pessimistic']:
    else:
        ax.set_ylim(y_min - margin*0.3, y_max + margin)

legend_ax = fig.add_subplot(gs[:, 2])
legend_ax.axis('off')

legend_ax.text(0.5, 0.98, 'Events Reference', 
               ha='center', va='top', fontsize=13, fontweight='bold',
               transform=legend_ax.transAxes,
               bbox=dict(boxstyle='round,pad=0.5', facecolor='lightgray', alpha=0.8, edgecolor='black', linewidth=2))

legend_ax.text(0.05, 0.94, 'EVENT NUMBERS', 
               ha='left', va='top', fontsize=11, fontweight='bold',
               transform=legend_ax.transAxes)

y_start = 0.91
y_spacing = 0.038

for i, (date_str, event_name, color, _) in enumerate(major_events):
    y_pos = y_start - (i * y_spacing)
    event_num = event_name.split('.')[0]
    event_desc = event_name.split('. ')[1]
    event_date = pd.to_datetime(date_str).strftime('%b %y')
    
    legend_ax.text(0.08, y_pos, event_num, ha='center', va='center',
                  fontsize=7, fontweight='bold', color=color,
                  transform=legend_ax.transAxes,
                  bbox=dict(boxstyle='circle,pad=0.3', facecolor='white', 
                           edgecolor=color, linewidth=1.5))
    
    legend_ax.text(0.15, y_pos, f'{event_desc}\n({event_date})', 
                  ha='left', va='center', fontsize=7,
                  transform=legend_ax.transAxes)

color_y_start = 0.06
legend_ax.text(0.05, color_y_start + 0.04, 'COLOR CODING', 
               ha='left', va='top', fontsize=11, fontweight='bold',
               transform=legend_ax.transAxes)

color_categories = [
    ('red', 'Violence/Crisis'),
    ('green', 'Positive Political'),
    ('blue', 'Reforms'),
    ('orange', 'Economic/Social')
]

y_color = color_y_start
for color, category in color_categories:
    legend_ax.add_patch(plt.Rectangle((0.05, y_color - 0.012), 0.04, 0.02,
                                     facecolor=color, edgecolor='black', 
                                     linewidth=1.5, alpha=0.8,
                                     transform=legend_ax.transAxes))
    
    legend_ax.text(0.11, y_color, category, 
                  ha='left', va='center', fontsize=8,
                  transform=legend_ax.transAxes)
    
    y_color -= 0.022

plt.suptitle('Individual Emotion & Sentiment Trends with Numbered Historical Events',
             fontsize=16, fontweight='bold', y=0.995)

plt.savefig('../graphs/individual_emotions_with_events_enhanced.png', dpi=300, bbox_inches='tight')
plt.close()
