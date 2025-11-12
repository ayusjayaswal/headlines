import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;

public class diff {

	public static void main(String[] args) throws Exception {
		String base = "../analysis/";
		List<String> files = List.of("yearly", "monthly", "monthwise");

		for (String name : files) {
			String input = base + name + ".csv";
			String diffOut = base + name + "_diff.csv";
			String zOut = base + name + "_zscore.csv";

			Map<String, Map<String, Double>> data = readData(input);
			Map<String, Map<String, Double>> diffs = computeDiffs(data);
			Map<String, Map<String, Double>> zscores = computeZscores(data);

			writeData(diffOut, diffs);
			writeData(zOut, zscores);

		}
	}

	private static Map<String, Map<String, Double>> readData(String path) throws IOException {
		Map<String, Map<String, Double>> data = new LinkedHashMap<>();
		List<String> lines = Files.readAllLines(Paths.get(path));
		if (lines.size() <= 1) return data;
		String[] headers = lines.get(0).split(",");

		for (int i = 1; i < lines.size(); i++) {
			String[] parts = lines.get(i).split(",");
			if (parts.length < headers.length) continue;
			String key = parts[0].trim();
			Map<String, Double> map = new HashMap<>();
			for (int j = 1; j < headers.length; j++) {
				try {
					map.put(headers[j], Double.parseDouble(parts[j]));
				} catch (Exception e) {
					map.put(headers[j], 0.0);
				}
			}
			data.put(key, map);
		}
		return data;
	}

	private static Map<String, Map<String, Double>> computeDiffs(Map<String, Map<String, Double>> data) {
		Map<String, Map<String, Double>> diffs = new LinkedHashMap<>();
		List<String> keys = new ArrayList<>(data.keySet());
		// Sort numerically if possible, otherwise lexicographically
		try {
			keys.sort(Comparator.comparingInt(Integer::parseInt));
		} catch (Exception e) {
			Collections.sort(keys);
		}

		for (int i = 1; i < keys.size(); i++) {
			String currKey = keys.get(i);
			String prevKey = keys.get(i - 1);
			Map<String, Double> curMap = data.get(currKey);
			Map<String, Double> prevMap = data.get(prevKey);
			Map<String, Double> diff = new HashMap<>();

			for (String k : curMap.keySet()) {
				double curVal = curMap.getOrDefault(k, 0.0);
				double prevVal = prevMap.getOrDefault(k, 0.0);
				diff.put(k, curVal - prevVal);
			}
			diffs.put(currKey, diff);
		}
		return diffs;
	}

	private static Map<String, Map<String, Double>> computeZscores(Map<String, Map<String, Double>> data) {
		Map<String, List<Double>> byField = new HashMap<>();
		for (Map<String, Double> map : data.values()) {
			for (Map.Entry<String, Double> e : map.entrySet()) {
				byField.computeIfAbsent(e.getKey(), k -> new ArrayList<>()).add(e.getValue());
			}
		}

		Map<String, Double> mean = new HashMap<>();
		Map<String, Double> stddev = new HashMap<>();

		for (String f : byField.keySet()) {
			List<Double> vals = byField.get(f);
			double m = vals.stream().mapToDouble(Double::doubleValue).average().orElse(0.0);
			double s = Math.sqrt(vals.stream().mapToDouble(v -> Math.pow(v - m, 2)).average().orElse(0.0));
			mean.put(f, m);
			stddev.put(f, s == 0 ? 1e-9 : s);
		}

		Map<String, Map<String, Double>> zscores = new LinkedHashMap<>();
		for (var entry : data.entrySet()) {
			String key = entry.getKey();
			Map<String, Double> zmap = new HashMap<>();
			for (String f : entry.getValue().keySet()) {
				double val = entry.getValue().getOrDefault(f, 0.0);
				double z = (val - mean.get(f)) / stddev.get(f);
				zmap.put(f, z);
			}
			zscores.put(key, zmap);
		}

		return zscores;
	}

	private static void writeData(String output, Map<String, Map<String, Double>> data) throws IOException {
		if (data.isEmpty()) return;
		List<String> headers = new ArrayList<>(data.values().iterator().next().keySet());
		StringBuilder sb = new StringBuilder("key," + String.join(",", headers) + "\n");
		for (Map.Entry<String, Map<String, Double>> e : data.entrySet()) {
			sb.append(e.getKey());
			for (String h : headers) {
				sb.append(",").append(e.getValue().getOrDefault(h, 0.0));
			}
			sb.append("\n");
		}
		Files.write(Paths.get(output), sb.toString().getBytes());
	}
}
