using UnityEngine;

/// <summary>
/// Simple health and respawn system for players
/// Includes death tracking for ML analysis
/// </summary>
public class HealthSystem : MonoBehaviour
{
    [Header("Health Settings")]
    public float maxHealth = 100f;
    public float currentHealth;
    public float respawnTime = 3f;
    
    [Header("Respawn Settings")]
    public Transform[] spawnPoints;
    
    // Private variables
    private PlayerController playerController;
    private Weapon weapon;
    private bool isDead = false;
    private Vector3 spawnPosition;
    private Quaternion spawnRotation;
    
    // Statistics for ML analysis
    public int deaths = 0;
    public int kills = 0;
    public float timeAlive = 0f;
    private float respawnTimer;
    
    void Start()
    {
        currentHealth = maxHealth;
        playerController = GetComponent<PlayerController>();
        weapon = GetComponentInChildren<Weapon>();
        
        // Store initial spawn position
        spawnPosition = transform.position;
        spawnRotation = transform.rotation;
        
        Debug.Log($"[ML_DATA] Player {gameObject.name} spawned with {maxHealth} health");
    }
    
    void Update()
    {
        if (!isDead)
        {
            timeAlive += Time.deltaTime;
        }
        else
        {
            respawnTimer += Time.deltaTime;
            if (respawnTimer >= respawnTime)
            {
                Respawn();
            }
        }
    }
    
    /// <summary>
    /// Apply damage to player
    /// </summary>
    public void TakeDamage(float damage, GameObject attacker)
    {
        if (isDead) return;
        
        currentHealth -= damage;
        
        Debug.Log($"[ML_DATA] Player {gameObject.name} took {damage} damage from {attacker?.name}, health: {currentHealth}/{maxHealth}");
        
        if (currentHealth <= 0)
        {
            Die(attacker);
        }
    }
    
    /// <summary>
    /// Handle player death
    /// </summary>
    void Die(GameObject killer)
    {
        isDead = true;
        deaths++;
        respawnTimer = 0f;
        
        // Disable player controls
        if (playerController != null)
        {
            playerController.enabled = false;
        }
        
        // Disable weapon
        if (weapon != null)
        {
            weapon.enabled = false;
        }
        
        // Log death data for ML analysis
        string deathData = $"DEATH_DATA:Victim={gameObject.name},Killer={killer?.name},TimeAlive={timeAlive:F2},TotalDeaths={deaths},Cheats={GetPlayerCheatStatus()}";
        Debug.Log($"[ML_DATA] {deathData}");
        
        // Update killer's stats
        if (killer != null)
        {
            HealthSystem killerHealth = killer.GetComponent<HealthSystem>();
            if (killerHealth != null)
            {
                killerHealth.kills++;
                string killData = $"KILL_DATA:Killer={killer.name},Victim={gameObject.name},TotalKills={killerHealth.kills},Cheats={killerHealth.GetPlayerCheatStatus()}";
                Debug.Log($"[ML_DATA] {killData}");
            }
        }
        
        // Hide player (could play death animation instead)
        gameObject.SetActive(false);
        
        Debug.Log($"Player {gameObject.name} died. Respawning in {respawnTime} seconds...");
    }
    
    /// <summary>
    /// Respawn player at random spawn point
    /// </summary>
    void Respawn()
    {
        isDead = false;
        currentHealth = maxHealth;
        timeAlive = 0f;
        
        // Choose random spawn point
        if (spawnPoints.Length > 0)
        {
            Transform spawnPoint = spawnPoints[Random.Range(0, spawnPoints.Length)];
            spawnPosition = spawnPoint.position;
            spawnRotation = spawnPoint.rotation;
        }
        
        // Reset player position and rotation
        transform.position = spawnPosition;
        transform.rotation = spawnRotation;
        
        // Re-enable player controls
        if (playerController != null)
        {
            playerController.enabled = true;
        }
        
        // Re-enable weapon
        if (weapon != null)
        {
            weapon.enabled = true;
        }
        
        // Show player
        gameObject.SetActive(true);
        
        // Log respawn data
        string respawnData = $"RESPAWN_DATA:Player={gameObject.name},Position={spawnPosition},TotalDeaths={deaths},Cheats={GetPlayerCheatStatus()}";
        Debug.Log($"[ML_DATA] {respawnData}");
        
        Debug.Log($"Player {gameObject.name} respawned");
    }
    
    /// <summary>
    /// Heal player (for powerups or testing)
    /// </summary>
    public void Heal(float amount)
    {
        currentHealth = Mathf.Min(currentHealth + amount, maxHealth);
        Debug.Log($"Player {gameObject.name} healed for {amount}, health: {currentHealth}/{maxHealth}");
    }
    
    /// <summary>
    /// Get current health percentage
    /// </summary>
    public float GetHealthPercentage()
    {
        return currentHealth / maxHealth;
    }
    
    /// <summary>
    /// Get player cheat status for logging
    /// </summary>
    string GetPlayerCheatStatus()
    {
        if (playerController != null && weapon != null)
        {
            return $"Player:{playerController.GetCheatStatus()},Weapon:{weapon.GetCheatStatus()}";
        }
        return "Unknown";
    }
    
    /// <summary>
    /// Get player statistics for ML analysis
    /// </summary>
    public string GetPlayerStats()
    {
        return $"Player={gameObject.name},Kills={kills},Deaths={deaths},KDR={GetKDR():F2},TimeAlive={timeAlive:F2},Cheats={GetPlayerCheatStatus()}";
    }
    
    /// <summary>
    /// Calculate kill/death ratio
    /// </summary>
    public float GetKDR()
    {
        if (deaths == 0) return kills;
        return (float)kills / deaths;
    }
    
    /// <summary>
    /// Reset all stats (for new rounds)
    /// </summary>
    public void ResetStats()
    {
        kills = 0;
        deaths = 0;
        timeAlive = 0f;
        currentHealth = maxHealth;
        isDead = false;
        
        Debug.Log($"[ML_DATA] Stats reset for player {gameObject.name}");
    }
}
