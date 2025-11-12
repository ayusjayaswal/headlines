import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

major_events = [
    ('2001-09-11', '9/11\nAttacks', 'red', 0.95),
    ('2001-12-13', 'Parliament\nAttack', 'red', 0.90),
    ('2002-02-27', 'Gujarat\nRiots', 'red', 0.85),
    ('2002-09-24', 'Akshardham\nAttack', 'red', 0.80),
    ('2004-05-13', 'UPA\nVictory', 'green', 0.95),
    ('2004-12-26', 'Indian Ocean\nTsunami', 'red', 0.90),
    ('2006-07-11', 'Mumbai Train\nBlasts', 'red', 0.85),
    ('2008-09-15', 'Lehman\nCollapse', 'orange', 0.80),
    ('2008-11-26', 'Mumbai\n26/11', 'red', 0.95),
    ('2011-08-16', 'Anna Hazare\nMovement', 'blue', 0.90),
    ('2012-12-16', 'Nirbhaya\nCase', 'red', 0.85),
    ('2013-02-21', 'Hyderabad\nBlasts', 'red', 0.80),
    ('2014-05-16', 'Modi\nElection', 'green', 0.95),
    ('2016-09-18', 'Uri\nAttack', 'red', 0.90),
    ('2016-11-08', 'Demoneti-\nzation', 'orange', 0.85),
    ('2017-08-25', 'Ram Rahim\nVerdict', 'orange', 0.80),
    ('2019-02-14', 'Pulwama\nAttack', 'red', 0.95),
    ('2019-05-23', 'Modi\nRe-elected', 'green', 0.90),
    ('2019-08-05', 'Article 370\nAbrogated', 'blue', 0.85),
    ('2020-03-25', 'COVID\nLockdown', 'red', 0.80),
    ('2021-04-01', 'COVID\n2nd Wave', 'red', 0.95),
    ('2021-09-08', 'Farmers\nProtest Peak', 'orange', 0.90),
]

plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['font.size'] = 10

Path('../graphs').mkdir(parents=True, exist_ok=True)

emotion_colors = {
    'trust': '#FFD700',      # Gold
    'surprise': '#FF69B4',   # Hot Pink
    'negative': '#DC143C',   # Crimson
    'joy': '#FFA500',        # Orange
    'anticipation': '#9370DB', # Medium Purple
    'sadness': '#4682B4',    # Steel Blue
    'positive': '#32CD32',   # Lime Green
    'disgust': '#8B4513',    # Saddle Brown
    'anger': '#FF4500',      # Orange Red
    'fear': '#2F4F4F'        # Dark Slate Gray
}

print("Creating Monthly plots...")

monthly_df = pd.read_csv('../analysis/monthly.csv')
monthly_df['period'] = pd.to_datetime(monthly_df['period'])

fig, ax = plt.subplots(figsize=(16, 8))
emotions = ['trust', 'surprise', 'negative', 'joy', 'anticipation', 
            'sadness', 'positive', 'disgust', 'anger', 'fear']

emotion_data = monthly_df[emotions].values.T
x = np.arange(len(monthly_df))

ax.stackplot(x, *emotion_data, 
             labels=emotions,
             colors=[emotion_colors[e] for e in emotions],
             alpha=0.8)

ax.set_xlabel('Time Period', fontsize=12, fontweight='bold')
ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold')
ax.set_title('Monthly Emotion Distribution Over Time (Stacked Area)', 
             fontsize=14, fontweight='bold', pad=20)

tick_positions = np.arange(0, len(monthly_df), 12)
tick_labels = [monthly_df['period'].iloc[i].strftime('%Y-%m') 
               for i in tick_positions]
ax.set_xticks(tick_positions)
ax.set_xticklabels(tick_labels, rotation=45, ha='right')

ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1), 
          frameon=True, fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('../graphs/monthly_emotions_area.png', dpi=300, bbox_inches='tight')
plt.close()

fig, ax = plt.subplots(figsize=(16, 8))

ax.fill_between(monthly_df['period'], 0, monthly_df['optimistic'], 
                label='Optimistic', color='#2ECC71', alpha=0.8)
ax.fill_between(monthly_df['period'], monthly_df['optimistic'], 100, 
                label='Pessimistic', color='#E74C3C', alpha=0.8)

ax.plot(monthly_df['period'], monthly_df['optimistic'], 
        color='black', linewidth=1.5, alpha=0.7, linestyle='--')

ax.set_xlabel('Time Period', fontsize=12, fontweight='bold')
ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold')
ax.set_title('Monthly Optimistic vs Pessimistic Sentiment Over Time (Stacked Area)', 
             fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='best', fontsize=12, frameon=True)
ax.grid(True, alpha=0.3)
ax.set_ylim(0, 100)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('../graphs/monthly_optimistic_pessimistic.png', dpi=300, bbox_inches='tight')
plt.close()


print("Creating Yearly plots...")

yearly_df = pd.read_csv('../analysis/yearly.csv')

fig, ax = plt.subplots(figsize=(14, 8))

x_years = np.arange(len(yearly_df))
emotion_data_yearly = yearly_df[emotions].values.T

ax.stackplot(x_years, *emotion_data_yearly,
             labels=emotions,
             colors=[emotion_colors[e] for e in emotions],
             alpha=0.8)

ax.set_xlabel('Year', fontsize=12, fontweight='bold')
ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold')
ax.set_title('Yearly Emotion Distribution (Stacked Area)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x_years)
ax.set_xticklabels(yearly_df['year'])
ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1), fontsize=10, frameon=True)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('../graphs/yearly_emotions_area.png', dpi=300, bbox_inches='tight')
plt.close()

fig, ax = plt.subplots(figsize=(12, 8))
x = np.arange(len(yearly_df))
width = 0.6

bars1 = ax.bar(x, yearly_df['optimistic'], width, 
               label='Optimistic', color='#2ECC71', alpha=0.8)
bars2 = ax.bar(x, yearly_df['pessimistic'], width, bottom=yearly_df['optimistic'],
               label='Pessimistic', color='#E74C3C', alpha=0.8)

for i, bar in enumerate(bars1):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height/2,
            f'{height:.1f}%', ha='center', va='center', 
            fontsize=11, fontweight='bold', color='white', rotation=90)

for i, bar in enumerate(bars2):
    height = bar.get_height()
    bottom = yearly_df['optimistic'].iloc[i]
    ax.text(bar.get_x() + bar.get_width()/2., bottom + height/2,
            f'{height:.1f}%', ha='center', va='center', 
            fontsize=11, fontweight='bold', color='white', rotation=90)

ax.set_xlabel('Year', fontsize=12, fontweight='bold')
ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold')
ax.set_title('Yearly Optimistic vs Pessimistic Sentiment (Stacked)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(yearly_df['year'])
ax.legend(loc='best', fontsize=11, frameon=True)
ax.grid(True, alpha=0.3, axis='y')
ax.set_ylim(0, 100)
plt.tight_layout()
plt.savefig('../graphs/yearly_optimistic_pessimistic.png', dpi=300, bbox_inches='tight')
plt.close()

fig, ax = plt.subplots(figsize=(12, 8))
bars = ax.bar(yearly_df['year'], yearly_df['articles'], 
              color='#3498DB', alpha=0.8, edgecolor='black', linewidth=1.5)

for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height/2,
            f'{int(height):,}', ha='center', va='center', 
            fontsize=12, fontweight='bold', rotation=90, color='white')

ax.set_xlabel('Year', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Articles', fontsize=12, fontweight='bold')
ax.set_title('Yearly Article Count', fontsize=14, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig('../graphs/yearly_articles.png', dpi=300, bbox_inches='tight')
plt.close()

print("Creating Monthwise plots...")

monthwise_df = pd.read_csv('../analysis/monthwise.csv')
month_order = ['January', 'February', 'March', 'April', 'May', 'June',
               'July', 'August', 'September', 'October', 'November', 'December']
monthwise_df['month'] = pd.Categorical(monthwise_df['month'], 
                                        categories=month_order, ordered=True)
monthwise_df = monthwise_df.sort_values('month')

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), 
                                gridspec_kw={'height_ratios': [3, 1]})

x = np.arange(len(monthwise_df))
width = 0.6
bottom = np.zeros(len(monthwise_df))

for emotion in emotions:
    bars = ax1.bar(x, monthwise_df[emotion], width, bottom=bottom,
                   label=emotion, color=emotion_colors[emotion], alpha=0.8)
    
    for i, bar in enumerate(bars):
        height = bar.get_height()
        if height > 2:  
            ax1.text(bar.get_x() + bar.get_width()/2., 
                    bottom[i] + height/2.,
                    f'{height:.1f}%', ha='center', va='center', 
                    fontsize=8, fontweight='bold', color='white')
    
    bottom += monthwise_df[emotion]

ax1.set_ylabel('Cumulative Percentage (%)', fontsize=12, fontweight='bold')
ax1.set_title('Monthwise Emotion Distribution (Stacked)', 
              fontsize=14, fontweight='bold', pad=20)
ax1.set_xticks(x)
ax1.set_xticklabels(monthwise_df['month'], rotation=45, ha='right')
ax1.legend(loc='upper left', bbox_to_anchor=(1.01, 1), fontsize=10, frameon=True)
ax1.grid(True, alpha=0.3, axis='y')
ax1.set_ylim(0, 105)

bars = ax2.bar(x, monthwise_df['articles'], width, 
               color='#3498DB', alpha=0.8, edgecolor='black', linewidth=1)

for i, bar in enumerate(bars):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(height):,}', ha='center', va='bottom', fontsize=9, fontweight='bold')

ax2.set_xlabel('Month', fontsize=12, fontweight='bold')
ax2.set_ylabel('Article Count', fontsize=12, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(monthwise_df['month'], rotation=45, ha='right')
ax2.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('../graphs/monthwise_emotions_stacked.png', dpi=300, bbox_inches='tight')
plt.close()

fig, ax = plt.subplots(figsize=(14, 8))
x = np.arange(len(monthwise_df))
width = 0.6

bars1 = ax.bar(x, monthwise_df['optimistic'], width, 
               label='Optimistic', color='#2ECC71', alpha=0.8)
bars2 = ax.bar(x, monthwise_df['pessimistic'], width, 
               bottom=monthwise_df['optimistic'],
               label='Pessimistic', color='#E74C3C', alpha=0.8)

for i, bar in enumerate(bars1):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height/2,
            f'{height:.1f}%', ha='center', va='center', 
            fontsize=10, fontweight='bold', color='white')

for i, bar in enumerate(bars2):
    height = bar.get_height()
    bottom = monthwise_df['optimistic'].iloc[i]
    ax.text(bar.get_x() + bar.get_width()/2., bottom + height/2,
            f'{height:.1f}%', ha='center', va='center', 
            fontsize=10, fontweight='bold', color='white')

ax.set_xlabel('Month', fontsize=12, fontweight='bold')
ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold')
ax.set_title('Monthwise Optimistic vs Pessimistic Sentiment (Stacked)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(monthwise_df['month'], rotation=45, ha='right')
ax.legend(loc='best', fontsize=11, frameon=True)
ax.grid(True, alpha=0.3, axis='y')
ax.set_ylim(0, 100)
plt.tight_layout()
plt.savefig('../graphs/monthwise_optimistic_pessimistic.png', dpi=300, bbox_inches='tight')
plt.close()

print("Creating enhanced variation charts...")

monthly_diff_df = pd.read_csv('../analysis/monthly_diff.csv')
monthly_diff_df['key'] = pd.to_datetime(monthly_diff_df['key'])

fig, ax = plt.subplots(figsize=(16, 8))

for emotion in emotions:
    changes = monthly_diff_df[emotion].values
    exaggerated = np.sign(changes) * (np.abs(changes) ** 0.7) * 3
    
    ax.plot(monthly_diff_df['key'], exaggerated, 
            label=emotion, color=emotion_colors[emotion], 
            linewidth=2.5, alpha=0.85)

ax.axhline(y=0, color='black', linestyle='-', linewidth=1.5, alpha=0.5)
ax.set_xlabel('Time Period', fontsize=12, fontweight='bold')
ax.set_ylabel('Change Magnitude (Exaggerated)', fontsize=12, fontweight='bold')
ax.set_title('Monthly Emotion Changes - Exaggerated Variations', 
             fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1), fontsize=10, frameon=True)
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('../graphs/monthly_changes_exaggerated.png', dpi=300, bbox_inches='tight')
plt.close()

fig, axes = plt.subplots(2, 5, figsize=(20, 10))
axes = axes.flatten()

for idx, emotion in enumerate(emotions):
    ax = axes[idx]
    
    emotion_values = monthly_df[emotion]
    
    min_val = emotion_values.min()
    max_val = emotion_values.max()
    margin = (max_val - min_val) * 0.1
    
    ax.plot(monthly_df['period'], emotion_values, 
            color=emotion_colors[emotion], linewidth=2.5, alpha=0.8)
    ax.fill_between(monthly_df['period'], emotion_values, 
                    alpha=0.4, color=emotion_colors[emotion])
    
    ax.set_ylim(min_val - margin, max_val + margin)
    
    ax.set_title(f'{emotion.capitalize()}\n(Range: {min_val:.1f}% - {max_val:.1f}%)', 
                fontsize=11, fontweight='bold')
    ax.set_xlabel('Time', fontsize=9)
    ax.set_ylabel('Percentage (%)', fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.tick_params(axis='x', rotation=45, labelsize=7)

plt.suptitle('Individual Emotion Trends - Zoomed to Show Variations', 
             fontsize=14, fontweight='bold', y=0.995)
plt.tight_layout()
plt.savefig('../graphs/emotion_trends_zoomed.png', dpi=300, bbox_inches='tight')
plt.close()

monthly_zscore_df = pd.read_csv('../analysis/monthly_zscore.csv')
monthly_zscore_df['key'] = pd.to_datetime(monthly_zscore_df['key'])

fig, axes = plt.subplots(5, 2, figsize=(20, 16))
axes = axes.flatten()

for idx, emotion in enumerate(emotions):
    ax = axes[idx]
    
    ax.plot(monthly_zscore_df['key'], monthly_zscore_df[emotion], 
            color=emotion_colors[emotion], linewidth=2.5, alpha=0.95)
    
    ax.fill_between(monthly_zscore_df['key'], monthly_zscore_df[emotion], 2,
                    where=(monthly_zscore_df[emotion] > 2),
                    alpha=0.4, color='red', label='High anomaly')
    ax.fill_between(monthly_zscore_df['key'], monthly_zscore_df[emotion], -2,
                    where=(monthly_zscore_df[emotion] < -2),
                    alpha=0.4, color='blue', label='Low anomaly')
    
    for date_str, event_name, color, _ in major_events:
        try:
            event_date = pd.to_datetime(date_str)
            if event_date >= monthly_zscore_df['key'].min() and event_date <= monthly_zscore_df['key'].max():
                ax.axvline(x=event_date, color=color, linestyle='--', linewidth=1, alpha=0.6)
        except:
            pass
    
    ax.axhline(y=0, color='black', linestyle='-', linewidth=1.2, alpha=0.6)
    ax.axhline(y=2, color='red', linestyle='--', linewidth=0.8, alpha=0.4)
    ax.axhline(y=-2, color='red', linestyle='--', linewidth=0.8, alpha=0.4)
    ax.fill_between(monthly_zscore_df['key'], -2, 2, alpha=0.08, color='gray')
    
    ax.set_title(f'{emotion.capitalize()}', fontsize=13, fontweight='bold')
    ax.set_ylabel('Z-Score', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.tick_params(axis='x', rotation=45, labelsize=8)
    
    if idx >= 8:
        ax.set_xlabel('Time Period', fontsize=10)

plt.suptitle('Monthly Emotion Z-Scores with Historical Events (Anomaly Detection)', 
             fontsize=15, fontweight='bold', y=0.996)
plt.tight_layout()
plt.savefig('../graphs/monthly_zscore_individual.png', dpi=300, bbox_inches='tight')
plt.close()

fig, ax = plt.subplots(figsize=(18, 8))

z_data = monthly_zscore_df[emotions].T.values
dates = monthly_zscore_df['key']

im = ax.imshow(z_data, aspect='auto', cmap='RdYlGn_r', vmin=-3, vmax=3, interpolation='nearest')

ax.set_yticks(np.arange(len(emotions)))
ax.set_yticklabels(emotions)

tick_positions = np.arange(0, len(dates), 12)
ax.set_xticks(tick_positions)
ax.set_xticklabels([dates.iloc[i].strftime('%Y-%m') for i in tick_positions], 
                    rotation=45, ha='right')

cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Z-Score', rotation=270, labelpad=20, fontsize=11, fontweight='bold')

ax.set_title('Emotion Z-Scores Heatmap - Identify Patterns and Anomalies', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xlabel('Time Period', fontsize=12, fontweight='bold')
ax.set_ylabel('Emotions', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('../graphs/monthly_zscore_heatmap.png', dpi=300, bbox_inches='tight')
plt.close()

fig, ax = plt.subplots(figsize=(22, 10))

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

for date_str, event_name, color, y_pos in major_events:
    try:
        event_date = pd.to_datetime(date_str)
        if event_date >= monthly_df['period'].min() and event_date <= monthly_df['period'].max():
            ax.axvline(x=event_date, color=color, linestyle='--', linewidth=2, alpha=0.7)
            
            y_position = y_min + (y_range * y_pos)
            ax.text(event_date, y_position, event_name, 
                   rotation=90, va='top', ha='right', fontsize=9, fontweight='bold', 
                   color='white', alpha=1,
                   bbox=dict(boxstyle='round,pad=0.5', facecolor=color, alpha=0.8, edgecolor='black', linewidth=1))
    except:
        pass

ax.set_xlabel('Time Period', fontsize=13, fontweight='bold')
ax.set_ylabel('Percentage (%)', fontsize=13, fontweight='bold')
ax.set_title('Key Emotions Timeline with Major Historical Events (India 2001-2022)', 
             fontsize=15, fontweight='bold', pad=20)
ax.legend(loc='upper left', fontsize=12, frameon=True, shadow=True)
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('../graphs/emotions_timeline_events.png', dpi=300, bbox_inches='tight')
plt.close()

print("Creating individual emotion + sentiment charts with events...")

fig = plt.figure(figsize=(24, 20))
gs = fig.add_gridspec(6, 2, hspace=0.4, wspace=0.3)

all_metrics = emotions + ['optimistic', 'pessimistic']
colors_all = {**emotion_colors, 'optimistic': '#2ECC71', 'pessimistic': '#E74C3C'}

for idx, metric in enumerate(all_metrics):
    ax = fig.add_subplot(gs[idx // 2, idx % 2])
    
    ax.plot(monthly_df['period'], monthly_df[metric], 
            color=colors_all[metric], linewidth=2.5, alpha=0.9)
    ax.fill_between(monthly_df['period'], monthly_df[metric], 
                    alpha=0.3, color=colors_all[metric])
    y_max = monthly_df[metric].max()
    y_min = monthly_df[metric].min()
    y_range = y_max - y_min
    
    for date_str, event_name, color, _ in major_events:
        try:
            event_date = pd.to_datetime(date_str)
            if event_date >= monthly_df['period'].min() and event_date <= monthly_df['period'].max():
                ax.axvline(x=event_date, color=color, linestyle='--', linewidth=1.2, alpha=0.5)
        except:
            pass
    
    ax.set_title(f'{metric.capitalize()} - Historical Context', 
                fontsize=12, fontweight='bold')
    ax.set_ylabel('Percentage (%)', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.tick_params(axis='x', rotation=45, labelsize=8)
    
    if metric in ['optimistic', 'pessimistic']:
        ax.set_ylim(0, 100)
    else:
        margin = y_range * 0.1
        ax.set_ylim(y_min - margin, y_max + margin)

plt.suptitle('Individual Emotion & Sentiment Trends with Historical Events', 
             fontsize=16, fontweight='bold', y=0.995)
plt.savefig('../graphs/individual_emotions_with_events.png', dpi=300, bbox_inches='tight')
plt.close()

fig, ax = plt.subplots(figsize=(14, 8))

anomaly_counts = {}
for emotion in emotions:
    high_anomalies = (monthly_zscore_df[emotion] > 2).sum()
    low_anomalies = (monthly_zscore_df[emotion] < -2).sum()
    anomaly_counts[emotion] = {'high': high_anomalies, 'low': low_anomalies}

emotion_names = list(anomaly_counts.keys())
high_counts = [anomaly_counts[e]['high'] for e in emotion_names]
low_counts = [anomaly_counts[e]['low'] for e in emotion_names]

x = np.arange(len(emotion_names))
width = 0.35

bars1 = ax.bar(x - width/2, high_counts, width, label='High Anomalies (>2 SD)', 
               color='#E74C3C', alpha=0.8)
bars2 = ax.bar(x + width/2, low_counts, width, label='Low Anomalies (<-2 SD)', 
               color='#3498DB', alpha=0.8)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}', ha='center', va='bottom', fontsize=10, fontweight='bold')

ax.set_xlabel('Emotions', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Anomalous Months', fontsize=12, fontweight='bold')
ax.set_title('Anomaly Frequency by Emotion (±2 Standard Deviations)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(emotion_names, rotation=45, ha='right')
ax.legend(loc='best', fontsize=11, frameon=True)
ax.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig('../graphs/anomaly_frequency.png', dpi=300, bbox_inches='tight')
plt.close()

print("All plots created successfully!")
