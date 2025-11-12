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
			String header = br.readLine();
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

				if (total <= 0) continue; 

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
