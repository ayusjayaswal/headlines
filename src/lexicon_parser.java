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
