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
