---
title: Good News - Bad News: A Computational Analysis of News Headlines
author: Ayush Jayaswal, 2023UGCS092
presented to: Prof. Alekha Kumar Mishra
---

## Abstract
This article presents an analysis of emotional patterns in headlines from a popular Indian Newspaper "The Times of India" over two decades, that is from 2001 to 2023, using computational linguistics and emotion lexicons.  
This study evaluates how emotional tones fluctuate across months and years, highlighting broader social and journalistic trends. These are also later mapped with historical events from the period to observe corelation between the two.
The core of this article is to implement Matcher library from Java and come up with interesting observations about Indian media circles in the process.
## 1. Introduction
News headlines provide a reflection of public mood, media framing, and socio-political discourse.  
The emotions embedded; whether positive or negative, optimistic or pessimistic—shape audience perception.  
This study evaluates those emotions to analyze how the emotional bias of news changes over time.

The study is based on a corpus of over 3876557 headlines, processed, scored, normalized, and visualized to reveal insights such as:
- Months or years that show interestin trends in optimism or pessimism.
- How emotional diversity changes over time.
- Whether certain seasons or periods show dominant negative emotions.
- Analyse the effect of historical events on the mood and overall feelings in the headlines.

## Data Preparation
### Sources
#### Headline Dataset:
India Headline News Dataset — Kaggle Dataset by therohk(Rohit Kulkarni)
This news dataset is a persistent historical archive of noteable events in the Indian subcontinent from start-2001 to q2-2023, recorded in real-time by the journalists of India. It contains approximately 3.8 million events published by Times of India.
The dataset is available in public domain under the CC0: Public Domain liscence and is [available here](https://www.kaggle.com/datasets/therohk/india-headlines-news-dataset).

#### Emotion Lexicon:
The second part of the dataset is from NRC Sentiment and Emotion Lexicons

The NRC lexicon maps over 14,000 English words to eight core emotions — anger, fear, anticipation, trust, surprise, sadness, joy, disgust — and two sentiments — positive and negative.
This lexicon is a standard resource for emotion mining and computational linguistics and was used here to derive emotion-specific word lists for headline analysis.

#### Online Mirror
This work, codebase and observation files can be found online at [this github repository]().

### Lexicon Parsing and Preparation
The NRC lexicon file is formatted as:
```
word    emotion/sentiment    association_flag
```
Association_flag, when 1 means the word has an association with that emotion, 0 if it doesn't.

To simplify lookup and improve performance during analysis, the lexicon was split into several individual files, one per emotion. Each file (e.g., trust.txt, joy.txt, anger.txt) contains all words associated within the category.

The Java program below was used to parse and generate these files:
``` java
import java.io.*;
import java.util.*;

public class LexiconBuilder {
	public static void main(String[] args) throws IOException {
		File lexDir = new File("../lex");
		if (!lexDir.exists()) lexDir.mkdir();

		Map<String, Set<String>> emotionWords = new HashMap<>();

		try (BufferedReader br = new BufferedReader(new FileReader("../lexicons.txt"))) {
			String line;
			while ((line = br.readLine()) != null) {
				String[] parts = line.split("\t");
				if (parts.length < 3) continue;
				String word = parts[0].toLowerCase();
				String emotion = parts[1].toLowerCase();
				int flag = Integer.parseInt(parts[2]);
				if (flag == 1) {
					emotionWords.putIfAbsent(emotion, new HashSet<>());
					emotionWords.get(emotion).add(word);
				}
			}
		}

		for (String emotion : emotionWords.keySet()) {
			try (PrintWriter pw = new PrintWriter(new File("../lex/" + emotion + ".txt"))) {
				for (String word : emotionWords.get(emotion)) {
					pw.println(word);
				}
			}
			System.out.println("Created lex/" + emotion + ".txt with " + emotionWords.get(emotion).size() + " words.");
		}

		System.out.println("DONE :D");
	}
}
```
This code performs the following steps:
+ Reads the master NRC lexicon file line by line.
+ For each entry where the flag is 1, associates the word with its corresponding emotion.
+ Creates a folder ../lex and writes one text file per emotion containing all relevant words.
+ Outputs the count of words for each emotion for verification.
+ This structure allows efficient keyword-based emotion scoring across millions of headlines.

### Headline Scoring

The most important part of the analysis; we are now matching headlines and scoring them based on lexicon dataset we just procured. We'll process 3.8 million such strings so we'll need to optimize but we'll still require large amounts of compute.
following is the step by step:
+ We load lexicons; for each lexicon a compiled regex pattern is generated this gives nice matching with word boundaries.
+ We load ../headlines.csv line by line (in batches) and break timestamps from them.
+ Parallel Execution; batches of 10,000 lines are destributed among CPUs for multithreaded computing
+ Scoring we give each entity score based on how many words from the lexicon appear if an anger word appears twice the anger score of that entity is 2.
+ Store the output; we store this data in a csv file ../scored_headlines.csv these will be used for further analysis.

here is the Java code for the same
```java
import java.io.*;
import java.nio.file.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.concurrent.*;
import java.util.regex.*;
import java.util.stream.*;

public class HeadlineScorer {

    private static final int THREADS = Runtime.getRuntime().availableProcessors();
    private static final int BATCH_SIZE = 10000; 
    private static final DateTimeFormatter DATE_FMT = DateTimeFormatter.ofPattern("yyyyMMdd");

    private static Map<String, Set<String>> lexicons = new HashMap<>();
    private static Map<String, List<Pattern>> lexiconPatterns = new HashMap<>();

    public static void main(String[] args) throws Exception {
        Path lexDir = Paths.get("../lex");
        Path csvFile = Paths.get("../headlines.csv");
        Path outputFile = Paths.get("../scored_headlines.csv");

        loadLexicons(lexDir);

        ExecutorService executor = Executors.newFixedThreadPool(THREADS);
        long start = System.currentTimeMillis();

        try (BufferedReader br = Files.newBufferedReader(csvFile);
                BufferedWriter bw = Files.newBufferedWriter(outputFile)) {

            bw.write("ID,year,month,day,category,headline");
            for (String lex : lexicons.keySet()) bw.write("," + lex);
            bw.write(",optimistic,pessimistic,total_emotion_words\n");

            String line;
            int lineCount = 0;
            long totalLines = countLines(csvFile);
            System.out.println("Total lines to process: " + totalLines);
            System.out.println("Using " + THREADS + " threads\n");

            List<Future<StringBuilder>> futures = new ArrayList<>();
            List<String> batch = new ArrayList<>();

            br.readLine();

            while ((line = br.readLine()) != null) {
                batch.add(line);
                if (batch.size() >= BATCH_SIZE) {
                    futures.add(executor.submit(new Worker(batch, lineCount)));
                    lineCount += batch.size();
                    batch = new ArrayList<>();
                }

                if (lineCount % 100000 == 0 && lineCount > 0) {
                    double progress = (lineCount / (double) totalLines) * 100;
                    double elapsed = (System.currentTimeMillis() - start) / 1000.0;
                    double rate = lineCount / elapsed;
                    double remaining = (totalLines - lineCount) / rate;
                    System.out.printf(" Processed %d (%.2f%%) — ETA: %.1f sec%n", lineCount, progress, remaining);
                }

                if (futures.size() > THREADS * 2) {
                    for (Future<StringBuilder> f : futures) bw.write(f.get().toString());
                    futures.clear();
                }
            }

            if (!batch.isEmpty()) futures.add(executor.submit(new Worker(batch, lineCount)));
            for (Future<StringBuilder> f : futures) bw.write(f.get().toString());
        }

        executor.shutdown();
        executor.awaitTermination(1, TimeUnit.HOURS);

        long elapsed = (System.currentTimeMillis() - start) / 1000;
        System.out.println("\n✅ Completed in " + elapsed + " seconds.");
        System.out.println("Output written to: " + outputFile.toAbsolutePath());
    }

    private static void loadLexicons(Path dir) throws IOException {
        try (DirectoryStream<Path> stream = Files.newDirectoryStream(dir, "*.txt")) {
            for (Path file : stream) {
                String name = file.getFileName().toString().replace(".txt", "").toLowerCase();
                Set<String> words = Files.lines(file)
                    .map(String::toLowerCase)
                    .filter(s -> !s.isBlank())
                    .collect(Collectors.toSet());
                lexicons.put(name, words);

                List<Pattern> patterns = words.stream()
                    .map(w -> Pattern.compile("\\b" + Pattern.quote(w) + "\\b"))
                    .collect(Collectors.toList());
                lexiconPatterns.put(name, patterns);
            }
        }
    }

    private static long countLines(Path file) throws IOException {
        try (InputStream is = Files.newInputStream(file)) {
            byte[] buffer = new byte[8192];
            long count = 0;
            int n;
            while ((n = is.read(buffer)) > 0)
                for (int i = 0; i < n; i++)
                    if (buffer[i] == '\n') count++;
            return count;
        }
    }

    static class Worker implements Callable<StringBuilder> {
        private final List<String> lines;
        private final int startIndex;

        Worker(List<String> lines, int startIndex) {
            this.lines = new ArrayList<>(lines);
            this.startIndex = startIndex;
        }

        @Override
            public StringBuilder call() {
                StringBuilder sb = new StringBuilder();
                int localId = startIndex;

                for (String line : lines) {
                    localId++;
                    try {
                        String[] parts = parseCsvLine(line);
                        if (parts.length < 3) continue;

                        LocalDate date = LocalDate.parse(parts[0], DATE_FMT);
                        String category = parts[1];
                        String headline = parts[2].toLowerCase();

                        Map<String, Integer> counts = scoreHeadline(headline);

                        int optimistic = counts.getOrDefault("positive", 0)
                            + counts.getOrDefault("trust", 0)
                            + counts.getOrDefault("anticipation", 0)
                            + counts.getOrDefault("joy", 0);

                        int pessimistic = counts.getOrDefault("negative", 0)
                            + counts.getOrDefault("fear", 0)
                            + counts.getOrDefault("sadness", 0)
                            + counts.getOrDefault("disgust", 0);

                        int total = counts.values().stream().mapToInt(Integer::intValue).sum();

                        sb.append(localId).append(',')
                            .append(date.getYear()).append(',')
                            .append(date.getMonthValue()).append(',')
                            .append(date.getDayOfMonth()).append(',')
                            .append('"').append(category.replace("\"", "'")).append('"').append(',')
                            .append('"').append(headline.replace("\"", "'")).append('"');

                        for (String lex : lexicons.keySet())
                            sb.append(',').append(counts.getOrDefault(lex, 0));

                        sb.append(',').append(optimistic)
                            .append(',').append(pessimistic)
                            .append(',').append(total)
                            .append('\n');
                    } catch (Exception ignored) {}
                }

                return sb;
            }
    }

    private static Map<String, Integer> scoreHeadline(String headline) {
        Map<String, Integer> score = new HashMap<>();
        for (var entry : lexiconPatterns.entrySet()) {
            String category = entry.getKey();
            List<Pattern> patterns = entry.getValue();
            int count = 0;
            for (Pattern p : patterns) {
                Matcher m = p.matcher(headline);
                while (m.find()) count++;
            }
            score.put(category, count);
        }
        return score;
    }

    private static String[] parseCsvLine(String line) {
        List<String> parts = new ArrayList<>();
        boolean inQuotes = false;
        StringBuilder sb = new StringBuilder();

        for (char c : line.toCharArray()) {
            if (c == '"') inQuotes = !inQuotes;
            else if (c == ',' && !inQuotes) {
                parts.add(sb.toString());
                sb.setLength(0);
            } else sb.append(c);
        }
        parts.add(sb.toString());
        return parts.toArray(new String[0]);
    }
}
```
### Final scoring
This is the semi-final stage of the study. We now take the output file generated by the previous stage (scored_headlines.csv) and aggregate emotional scores across different temporal dimensions that is, yearly, monthly (by year), and monthwise (across all years). The goal here  is to understand how different emotions fluctuate over time in the news headlines.
```java
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;

public class EmotionAnalysis {

    static class Row {
        int year, month;
        double[] emotions;
        double totalWords;
        Row(int y, int m, double[] e, double t) {
            year = y; month = m; emotions = e; totalWords = t;
        }
    }

    static final String[] EMOTIONS = {
        "trust","surprise","negative","joy","anticipation",
        "sadness","positive","disgust","anger","fear"
    };
    static final String[] OPP = {"optimistic","pessimistic"};

    public static void main(String[] args) throws Exception {
        Path inputPath = Paths.get("../scored_headlines.csv");
        Path outDir = Paths.get("../analysis/");
        Files.createDirectories(outDir);

        List<Row> rows = new ArrayList<>();

        try (BufferedReader br = Files.newBufferedReader(inputPath)) {
            String header = br.readLine(); // skip header
            String line;
            while ((line = br.readLine()) != null) {
                String[] parts = parseCSVLine(line);
                if (parts.length < 19) continue;

                int year, month;
                double total;
                try {
                    year = Integer.parseInt(parts[1]);
                    month = Integer.parseInt(parts[2]);
                    total = Double.parseDouble(parts[18]);
                } catch (Exception e) {
                    continue;
                }

                if (total <= 0) continue; // skip rows with no emotion words

                double[] emo = new double[EMOTIONS.length + OPP.length];
                for (int i = 0; i < emo.length; i++) {
                    try {
                        emo[i] = Double.parseDouble(parts[6 + i]);
                    } catch (Exception e) {
                        emo[i] = 0;
                    }
                }
                rows.add(new Row(year, month, emo, total));
            }
        }

        if (rows.isEmpty()) {
            System.out.println("⚠️ No valid entries found. Check if total_emotion_words column > 0 in your CSV.");
            return;
        }

        Map<String, List<Row>> byYear = rows.stream()
            .collect(Collectors.groupingBy(r -> String.valueOf(r.year)));
        Map<String, List<Row>> byMonth = rows.stream()
            .collect(Collectors.groupingBy(r -> r.year + "-" + String.format("%02d", r.month)));
        Map<String, List<Row>> byMonthName = rows.stream()
            .collect(Collectors.groupingBy(r -> monthName(r.month)));

        writeGroup(byYear, outDir.resolve("yearly.csv"), "year");
        writeGroup(byMonth, outDir.resolve("monthly.csv"), "period");
        writeGroup(byMonthName, outDir.resolve("monthwise_summary.csv"), "month");

        System.out.println("✅ Analysis complete: results in ../analysis/");
    }

    static void writeGroup(Map<String, List<Row>> groups, Path file, String keyName) throws IOException {
        try (BufferedWriter bw = Files.newBufferedWriter(file)) {
            bw.write(keyName + "," + String.join(",", EMOTIONS) + "," +
                     String.join(",", OPP) + ",articles\n");

            for (String key : groups.keySet().stream().sorted().toList()) {
                List<Row> group = groups.get(key);
                double[] mean = new double[EMOTIONS.length + OPP.length];
                int[] nonzero = new int[mean.length];

                for (Row r : group) {
                    for (int i = 0; i < mean.length; i++) {
                        double val = r.emotions[i] / r.totalWords;
                        if (val > 0) {
                            mean[i] += val;
                            nonzero[i]++;
                        }
                    }
                }

                for (int i = 0; i < mean.length; i++) {
                    if (nonzero[i] > 0)
                        mean[i] /= nonzero[i];
                }

                double sumNormal = 0;
                for (int i = 0; i < EMOTIONS.length; i++) sumNormal += mean[i];
                double sumOpp = mean[EMOTIONS.length] + mean[EMOTIONS.length + 1];

                if (sumNormal > 0)
                    for (int i = 0; i < EMOTIONS.length; i++)
                        mean[i] = mean[i] / sumNormal * 100.0;
                if (sumOpp > 0) {
                    mean[EMOTIONS.length] = mean[EMOTIONS.length] / sumOpp * 100.0;
                    mean[EMOTIONS.length + 1] = mean[EMOTIONS.length + 1] / sumOpp * 100.0;
                }

                bw.write(key);
                for (double v : mean)
                    bw.write("," + String.format(Locale.US, "%.4f", v));
                bw.write("," + group.size() + "\n");
            }
        }
    }

    static String[] parseCSVLine(String line) {
        List<String> result = new ArrayList<>();
        boolean inQuotes = false;
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (c == '"') inQuotes = !inQuotes;
            else if (c == ',' && !inQuotes) {
                result.add(sb.toString());
                sb.setLength(0);
            } else {
                sb.append(c);
            }
        }
        result.add(sb.toString());
        return result.toArray(new String[0]);
    }

    static String monthName(int m) {
        return new java.text.DateFormatSymbols(Locale.US).getMonths()[m - 1];
    }
}
```
## Findings
### Monthwise Emotion Distribution
![](./graphs/monthwise_emotions_stacked.png)
The stacked bar chart (Figure 1) illustrates the cumulative monthly distribution of emotional tones across all analyzed headlines from The Times of India between 2001 and 2023.
Overall, the data reveals a remarkably consistent emotional composition throughout the calendar year.

Trust (≈13%) and Positive emotions (≈15%) remain the dominant affective categories across all months, suggesting a generally neutral-to-optimistic framing in Indian media headlines.

Negative emotions such as fear (~9.5%), anger (~8.5%), and sadness (~11%) maintain moderate but stable proportions, reflecting the regular coverage of crises, politics, and crime in daily reporting.

Minor month-to-month variations (within 0.2–0.3 percentage points) indicate that emotional framing in headlines is not strongly influenced by seasonal or temporal factors.

The lower panel, representing article count per month, shows an even distribution (~220,000 per month), implying no systematic publication bias that could distort emotional proportions.

Interpretation:
The monthwise consistency suggests that newsroom sentiment is largely dictated by event-driven cycles rather than temporal or editorial seasonality. In other words, changes in emotion intensity are linked more closely to specific events than to routine fluctuations in publication behavior.
### Temporal Trends and Historical Event Correlation
![](./graphs/emotions_timeline_events.png)
The second figure (Figure 2) traces longitudinal trends in four key emotions—Trust, Joy, Anger, and Fear—over two decades, aligned with notable Indian and global events. This timeline provides a powerful visualization of how real-world crises, political shifts, and national achievements correspond to emotional shifts in media narratives.

Fear peaks are clearly aligned with high-impact national and global crises:
+ 2001–2002: 9/11 attacks, Indian Parliament attack, and Gujarat riots.
+ 2008: Mumbai terrorist attacks.
+ 2020: COVID-19 lockdown period shows the highest recorded spike in fear (~10.5%).
+ Trust and Joy show corresponding drops during these same periods, reflecting the press’s amplification of national anxiety and uncertainty.
+ Trust surges are noticeable around moments of national pride or political transition:
+ 2004 (UPA Victory) and 2014 (Modi Election) both register clear upticks in trust and joy, consistent with electoral optimism.
+ A similar, though milder, increase follows the 2019 abrogation of Article 370.
+ Anger trends remain relatively stable, punctuated by local maxima near sociopolitical protests (e.g., Anna Hazare Movement 2011, Demonetization 2016, Farmers’ Protests 2021).
+ Long-term averages show Trust maintaining a leading share (~13%), followed by Fear (~9–10%), Anger (~8%), and Joy (~8%).

### Yearly Article Count (2001-2023)
![](./graphs/yearly_articles.png)
This bar chart tracks the annual volume of articles published by The Times of India over twenty-three years, revealing distinct phases in news production intensity. The visualization begins with modest coverage in the early 2000s, experiencing a dramatic surge from 2007 onwards that peaks during 2017-2018 with nearly 190,000 articles annually. This represents approximately a five-fold increase from the baseline established in 2001-2005. The data shows sustained high-volume production throughout the 2010-2018 period, followed by a notable decline beginning in 2019. Each bar contains vertical labels displaying precise article counts, enabling immediate quantitative assessment of year-over-year changes. The growth-peak-decline pattern observed here likely reflects the evolution of digital journalism infrastructure, the proliferation of online news platforms during the 2010s, and subsequent industry consolidation as media consumption shifted toward social platforms and alternative formats in recent years.

### Other Findings
#### Effect of significant historical events
![](./graphs/individual_emotions_with_events_enhanced.png)
#### Static nature of Emotioanal trends
![](./graphs/monthly_emotions_area.png)
#### Slightly Optimistic Nature of Headlines.
![](./graphs/yearly_optimistic_pessimistic.png)
#### Variations in Emotional Trends
![](./graphs/emotion_trends_zoomed.png)
