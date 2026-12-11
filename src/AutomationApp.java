import javax.swing.*;
import java.awt.*;
import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Stream;

public class AutomationApp extends JFrame {
    private final JTextArea logArea = new JTextArea(15, 45);
    private final JButton cleanDlBtn = new JButton("Sort Downloads");
    private final JButton cleanDcBtn = new JButton("Sort Documents");
    private final JButton healthBtn = new JButton("Check Health");

    public AutomationApp() {
        setTitle("PC AUTOMATION COMMAND CENTER");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLayout(new BorderLayout(10, 10));

        logArea.setEditable(false);
        logArea.setBackground(new Color(30, 30, 30));
        logArea.setForeground(new Color(220, 220, 220));
        logArea.setFont(new Font("Consolas", Font.PLAIN, 14));

        JPanel btnPanel = new JPanel();
        btnPanel.add(cleanDlBtn);
        btnPanel.add(cleanDcBtn);
        btnPanel.add(healthBtn);

        add(btnPanel, BorderLayout.NORTH);
        add(new JScrollPane(logArea), BorderLayout.CENTER);

        cleanDlBtn.addActionListener(e -> runWorker("cleanup.py", "--target", "downloads"));
        cleanDcBtn.addActionListener(e -> runWorker("cleanup.py", "--target", "documents"));
        healthBtn.addActionListener(e -> runWorker("system_health.py"));

        pack();
        setLocationRelativeTo(null);

    }

    private Path getAppDirectory() {
        try {
            Path codeLocation = Path.of(
                    AutomationApp.class.getProtectionDomain().getCodeSource().getLocation().toURI());
            return Files.isRegularFile(codeLocation) ? codeLocation.getParent() : codeLocation;
        } catch (Exception ignored) {
            return null;
        }
    }

    private Path resolveScriptPath(String scriptFileName) {
        List<Path> candidates = new ArrayList<>();
        candidates.add(Path.of("scripts", scriptFileName));
        candidates.add(Path.of("..", "scripts", scriptFileName));

        Path appDir = getAppDirectory();
        if (appDir != null) {
            candidates.add(appDir.resolve("scripts").resolve(scriptFileName));
            Path parentDir = appDir.getParent();
            if (parentDir != null) {
                candidates.add(parentDir.resolve("scripts").resolve(scriptFileName));
            }
        }

        for (Path candidate : candidates) {
            if (Files.exists(candidate)) {
                return candidate.toAbsolutePath().normalize();
            }
        }
        return Path.of("scripts", scriptFileName).toAbsolutePath().normalize();
    }

    private String findVenvPython(Path startDir) {
        Path current = startDir != null ? startDir.toAbsolutePath().normalize() : null;
        for (int depth = 0; depth < 5 && current != null; depth++) {
            for (Path venvPython : new Path[] {
                    current.resolve(Path.of(".venv", "Scripts", "python.exe")),
                    current.resolve(Path.of(".venv", "bin", "python"))
            }) {
                if (Files.isExecutable(venvPython)) {
                    return venvPython.toAbsolutePath().normalize().toString();
                }
            }
            current = current.getParent();
        }
        return null;
    }

    private String resolvePythonExecutable() {
        String envPython = System.getenv("PYTHON_EXECUTABLE");
        if (envPython != null && !envPython.isBlank()) {
            return envPython;
        }

        String venvFromCwd = findVenvPython(Path.of(""));
        if (venvFromCwd != null) {
            return venvFromCwd;
        }

        String venvFromApp = findVenvPython(getAppDirectory());
        if (venvFromApp != null) {
            return venvFromApp;
        }

        String pathEnv = System.getenv("PATH");
        if (pathEnv != null) {
            for (String dir : pathEnv.split(File.pathSeparator)) {
                if (dir.isBlank() || dir.toLowerCase().contains("windowsapps")) {
                    continue;
                }
                for (String exe : new String[] { "python.exe", "python3", "python" }) {
                    Path candidate = Path.of(dir, exe);
                    if (Files.isExecutable(candidate)) {
                        return candidate.toAbsolutePath().normalize().toString();
                    }
                }
            }
        }

        String localAppData = System.getenv("LOCALAPPDATA");
        if (localAppData != null) {
            Path pythonBase = Path.of(localAppData, "Programs", "Python");
            if (Files.isDirectory(pythonBase)) {
                try (Stream<Path> dirs = Files.list(pythonBase)) {
                    Path found = dirs
                            .filter(Files::isDirectory)
                            .sorted(Comparator.comparing((Path p) -> p.getFileName().toString()).reversed())
                            .map(p -> p.resolve("python.exe"))
                            .filter(Files::isExecutable)
                            .findFirst()
                            .orElse(null);
                    if (found != null) {
                        return found.toAbsolutePath().normalize().toString();
                    }
                } catch (Exception ignored) {
                }
            }
        }

        return System.getProperty("os.name", "").toLowerCase().contains("win") ? "py" : "python";
    }

    private void setButtonsEnabled(boolean enabled) {
        cleanDlBtn.setEnabled(enabled);
        cleanDcBtn.setEnabled(enabled);
        healthBtn.setEnabled(enabled);
    }

    private void runWorker(String scriptFileName, String... scriptArgs) {
        setButtonsEnabled(false);

        Path scriptPath = resolveScriptPath(scriptFileName);
        String displayName = scriptArgs.length > 0
                ? scriptPath.getFileName() + " " + String.join(" ", scriptArgs)
                : scriptPath.getFileName().toString();
        logArea.setText("\n>> running " + displayName + "...\n");

        SwingWorker<Integer, String> worker = new SwingWorker<>() {
            @Override
            protected Integer doInBackground() throws Exception {
                if (!Files.exists(scriptPath)) {
                    throw new java.io.FileNotFoundException("Script not found at " + scriptPath);
                }

                List<String> command = new ArrayList<>();
                command.add(resolvePythonExecutable());
                command.add("-u");
                command.add(scriptPath.toString());
                Collections.addAll(command, scriptArgs);

                ProcessBuilder pb = new ProcessBuilder(command);
                pb.redirectErrorStream(true); // Combine stdout and stderr
                Process process = pb.start();

                try (BufferedReader reader = new BufferedReader(
                        new InputStreamReader(process.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = reader.readLine()) != null) {
                        publish("   " + line);
                    }
                }

                return process.waitFor();
            }

            @Override
            protected void process(List<String> chunks) {
                for (String line : chunks) {
                    logArea.append(line + "\n");
                }
            }

            @Override
            protected void done() {
                try {
                    int exitCode = get();
                    logArea.append(">> Finished with exit code: " + exitCode + "\n");
                } catch (Exception ex) {
                    Throwable cause = ex.getCause() != null ? ex.getCause() : ex;
                    logArea.append("!! Error: " + cause.getMessage() + "\n");
                } finally {
                    setButtonsEnabled(true);
                }
            }
        };

        worker.execute();
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new AutomationApp().setVisible(true));
    }
}