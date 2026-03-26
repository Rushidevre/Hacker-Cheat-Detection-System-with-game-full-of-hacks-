using UnityEngine;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Game manager for score tracking and overall game state
/// Provides data collection for ML security research
/// </summary>
public class GameManager : MonoBehaviour
{
    [Header("Game Settings")]
    public int maxPlayers = 4;
    public float gameDuration = 300f; // 5 minutes
    public bool autoRestart = true;
    
    [Header("ML Data Collection")]
    public bool enableDataLogging = true;
    public float dataCollectionInterval = 1f; // Collect data every second
    
    // Private variables
    private List<GameObject> players;
    private List<HealthSystem> playerHealthSystems;
    private float gameTimer;
    private bool gameActive = true;
    private float dataCollectionTimer;
    
    // Singleton instance
    public static GameManager Instance;
    
    void Awake()
    {
        // Singleton pattern
        if (Instance == null)
        {
            Instance = this;
        }
        else
        {
            Destroy(gameObject);
            return;
        }
    }
    
    void Start()
    {
        InitializeGame();
        
        if (enableDataLogging)
        {
            Debug.Log("[ML_DATA_COLLECTION] Started - Game initialized for cheat detection research");
            LogGameStart();
        }
    }
    
    void Update()
    {
        if (!gameActive) return;
        
        // Update game timer
        gameTimer += Time.deltaTime;
        
        // Check for game end
        if (gameTimer >= gameDuration)
        {
            EndGame();
        }
        
        // Collect ML data at intervals
        if (enableDataLogging)
        {
            dataCollectionTimer += Time.deltaTime;
            if (dataCollectionTimer >= dataCollectionInterval)
            {
                CollectMLData();
                dataCollectionTimer = 0f;
            }
        }
        
        // Handle debug commands
        HandleDebugCommands();
    }
    
    /// <summary>
    /// Initialize the game and find all players
    /// </summary>
    void InitializeGame()
    {
        players = new List<GameObject>();
        playerHealthSystems = new List<HealthSystem>();
        
        // Find all players in the scene
        GameObject[] foundPlayers = GameObject.FindGameObjectsWithTag("Player");
        foreach (GameObject player in foundPlayers)
        {
            if (players.Count < maxPlayers)
            {
                players.Add(player);
                HealthSystem health = player.GetComponent<HealthSystem>();
                if (health != null)
                {
                    playerHealthSystems.Add(health);
                }
            }
        }
        
        Debug.Log($"Game initialized with {players.Count} players");
    }
    
    /// <summary>
    /// Collect data for ML analysis
    /// </summary>
    void CollectMLData()
    {
        foreach (HealthSystem playerHealth in playerHealthSystems)
        {
            if (playerHealth != null)
            {
                string dataPoint = GenerateDataPoint(playerHealth);
                Debug.Log($"[ML_DATA] {dataPoint}");
            }
        }
    }
    
    /// <summary>
    /// Generate comprehensive data point for ML analysis
    /// </summary>
    string GenerateDataPoint(HealthSystem playerHealth)
    {
        GameObject player = playerHealth.gameObject;
        PlayerController controller = player.GetComponent<PlayerController>();
        Weapon weapon = player.GetComponentInChildren<Weapon>();
        
        string data = $"TIMESTAMP={Time.time:F2}";
        data += $",PLAYER={player.name}";
        data += $",HEALTH={playerHealth.currentHealth}";
        data += $",POSITION={player.transform.position}";
        data += $",ROTATION={player.transform.rotation}";
        data += $",KILLS={playerHealth.kills}";
        data += $",DEATHS={playerHealth.deaths}";
        data += $",TIME_ALIVE={playerHealth.timeAlive:F2}";
        data += $",KDR={playerHealth.GetKDR():F2}";
        
        if (controller != null)
        {
            data += $",SPEED={controller.GetCurrentSpeed():F2}";
            data += $",CHEATS_PLAYER={controller.GetCheatStatus()}";
        }
        
        if (weapon != null)
        {
            data += $",CHEATS_WEAPON={weapon.GetCheatStatus()}";
        }
        
        // Add game context
        data += $",GAME_TIME={gameTimer:F2}";
        data += $",PLAYERS_ACTIVE={GetActivePlayerCount()}";
        
        return data;
    }
    
    /// <summary>
    /// Get count of active (non-dead) players
    /// </summary>
    int GetActivePlayerCount()
    {
        int count = 0;
        foreach (HealthSystem health in playerHealthSystems)
        {
            if (health != null && !health.isDead)
            {
                count++;
            }
        }
        return count;
    }
    
    /// <summary>
    /// Handle debug commands for testing
    /// </summary>
    void HandleDebugCommands()
    {
        // Press R to restart game
        if (Input.GetKeyDown(KeyCode.R))
        {
            RestartGame();
        }
        
        // Press L to toggle data logging
        if (Input.GetKeyDown(KeyCode.L))
        {
            enableDataLogging = !enableDataLogging;
            Debug.Log($"[ML_DATA_COLLECTION] {(enableDataLogging ? "ENABLED" : "DISABLED")}");
        }
        
        // Press P to print current stats
        if (Input.GetKeyDown(KeyCode.P))
        {
            PrintCurrentStats();
        }
        
        // Press E to export data (placeholder)
        if (Input.GetKeyDown(KeyCode.E))
        {
            Debug.Log("[ML_EXPORT] Data export requested - implement file export for ML training");
        }
    }
    
    /// <summary>
    /// Print current game statistics
    /// </summary>
    void PrintCurrentStats()
    {
        Debug.Log("=== CURRENT GAME STATS ===");
        Debug.Log($"Game Time: {gameTimer:F2}/{gameDuration}");
        Debug.Log($"Active Players: {GetActivePlayerCount()}/{players.Count}");
        
        foreach (HealthSystem playerHealth in playerHealthSystems)
        {
            if (playerHealth != null)
            {
                Debug.Log($"- {playerHealth.GetPlayerStats()}");
            }
        }
        Debug.Log("========================");
    }
    
    /// <summary>
    /// End the current game
    /// </summary>
    void EndGame()
    {
        gameActive = false;
        
        Debug.Log("=== GAME ENDED ===");
        PrintFinalStats();
        
        if (autoRestart)
        {
            Invoke("RestartGame", 5f);
        }
    }
    
    /// <summary>
    /// Print final game statistics
    /// </summary>
    void PrintFinalStats()
    {
        Debug.Log("=== FINAL GAME STATS ===");
        
        // Sort players by kills
        var sortedPlayers = playerHealthSystems.OrderByDescending(p => p.kills).ToList();
        
        for (int i = 0; i < sortedPlayers.Count; i++)
        {
            HealthSystem player = sortedPlayers[i];
            string rank = $"#{i + 1}";
            Debug.Log($"{rank} {player.GetPlayerStats()}");
        }
        
        Debug.Log("========================");
        LogGameEnd();
    }
    
    /// <summary>
    /// Restart the game
    /// </summary>
    void RestartGame()
    {
        gameTimer = 0f;
        gameActive = true;
        
        // Reset all player stats
        foreach (HealthSystem playerHealth in playerHealthSystems)
        {
            if (playerHealth != null)
            {
                playerHealth.ResetStats();
            }
        }
        
        Debug.Log("Game restarted!");
        LogGameStart();
    }
    
    /// <summary>
    /// Log game start for ML analysis
    /// </summary>
    void LogGameStart()
    {
        string logData = $"GAME_START:Time={Time.time:F2},Players={players.Count},Duration={gameDuration},MaxPlayers={maxPlayers}";
        Debug.Log($"[ML_GAME] {logData}");
    }
    
    /// <summary>
    /// Log game end for ML analysis
    /// </summary>
    void LogGameEnd()
    {
        string logData = $"GAME_END:Time={Time.time:F2},Duration={gameTimer:F2},Players={players.Count}";
        Debug.Log($"[ML_GAME] {logData}");
        
        // Log final player rankings
        var sortedPlayers = playerHealthSystems.OrderByDescending(p => p.kills).ToList();
        for (int i = 0; i < sortedPlayers.Count; i++)
        {
            HealthSystem player = sortedPlayers[i];
            string rankData = $"FINAL_RANK:Rank={i + 1},Player={player.gameObject.name},Kills={player.kills},Deaths={player.deaths},KDR={player.GetKDR():F2}";
            Debug.Log($"[ML_GAME] {rankData}");
        }
    }
    
    /// <summary>
    /// Get all players for external systems
    /// </summary>
    public List<GameObject> GetPlayers()
    {
        return players;
    }
    
    /// <summary>
    /// Get current game time
    /// </summary>
    public float GetGameTime()
    {
        return gameTimer;
    }
    
    /// <summary>
    /// Check if game is active
    /// </summary>
    public bool IsGameActive()
    {
        return gameActive;
    }
}
