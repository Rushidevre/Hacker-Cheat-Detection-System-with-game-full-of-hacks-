using UnityEngine;

/// <summary>
/// Simple weapon system with shooting mechanics and cheat detection
/// Includes detectable cheat behaviors for ML security research
/// </summary>
public class Weapon : MonoBehaviour
{
    [Header("Weapon Settings")]
    public float damage = 25f;
    public float range = 100f;
    public float fireRate = 0.2f; // Time between shots
    public float recoilAmount = 2f;
    public float bulletSpread = 0.1f;
    
    [Header("Cheat Detection Flags")]
    public bool noRecoilEnabled = false;
    public bool noSpreadEnabled = false;
    public bool rapidFireEnabled = false;
    public bool aimbotEnabled = false;
    
    // Private variables
    private Camera playerCamera;
    private float nextTimeToFire = 0f;
    private PlayerController playerController;
    private GameObject[] allPlayers;
    
    // Normal values for cheat detection comparison
    private float normalFireRate;
    private float normalRecoil;
    private float normalSpread;
    
    void Start()
    {
        playerCamera = GetComponentInParent<Camera>();
        playerController = GetComponentInParent<PlayerController>();
        
        // Store normal values for detection
        normalFireRate = fireRate;
        normalRecoil = recoilAmount;
        normalSpread = bulletSpread;
        
        // Find all players for aimbot targeting
        FindAllPlayers();
        
        Debug.Log($"[CHEAT_DETECTION] Weapon initialized for player {playerController.gameObject.name}");
    }
    
    void Update()
    {
        HandleCheatToggles();
        ApplyCheatEffects();
        
        if (Input.GetButton("Fire1") && Time.time >= nextTimeToFire)
        {
            Shoot();
        }
    }
    
    /// <summary>
    /// Handles shooting logic with raycast
    /// </summary>
    void Shoot()
    {
        // Calculate fire rate (may be modified by rapid fire cheat)
        float currentFireRate = rapidFireEnabled ? fireRate * 0.1f : fireRate;
        nextTimeToFire = Time.time + currentFireRate;
        
        if (rapidFireEnabled)
        {
            Debug.Log("[CHEAT_DETECTION] Rapid fire cheat detected - fire rate increased 10x");
        }
        
        // Calculate shoot direction
        Vector3 shootDirection = CalculateShootDirection();
        
        // Perform raycast
        RaycastHit hit;
        if (Physics.Raycast(playerCamera.transform.position, shootDirection, out hit, range))
        {
            // Check if we hit another player
            PlayerController hitPlayer = hit.collider.GetComponent<PlayerController>();
            if (hitPlayer != null && hitPlayer != playerController)
            {
                // Apply damage (would need health system)
                Debug.Log($"[CHEAT_DETECTION] Player {playerController.gameObject.name} hit {hitPlayer.gameObject.name} for {damage} damage");
                
                // You could call a TakeDamage method here
                // hitPlayer.TakeDamage(damage);
            }
            
            // Create visual effect (optional)
            // CreateImpactEffect(hit.point, hit.normal);
        }
        
        // Apply recoil if not disabled
        if (!noRecoilEnabled)
        {
            ApplyRecoil();
        }
        else
        {
            Debug.Log("[CHEAT_DETECTION] No recoil cheat detected");
        }
        
        // Log shot for analysis
        LogShotData(shootDirection, hit);
    }
    
    /// <summary>
    /// Calculate shooting direction with spread and aimbot
    /// </summary>
    Vector3 CalculateShootDirection()
    {
        Vector3 direction = playerCamera.transform.forward;
        
        // Apply aimbot if enabled
        if (aimbotEnabled)
        {
            direction = GetAimbotDirection();
            Debug.Log("[CHEAT_DETECTION] Aimbot cheat detected - auto-aiming at nearest enemy");
        }
        
        // Apply spread if not disabled
        if (!noSpreadEnabled)
        {
            // Add random spread
            float spreadX = Random.Range(-bulletSpread, bulletSpread);
            float spreadY = Random.Range(-bulletSpread, bulletSpread);
            direction += playerCamera.transform.right * spreadX + playerCamera.transform.up * spreadY;
        }
        else
        {
            Debug.Log("[CHEAT_DETECTION] No spread cheat detected");
        }
        
        return direction.normalized;
    }
    
    /// <summary>
    /// Get aimbot direction to nearest enemy
    /// </summary>
    Vector3 GetAimbotDirection()
    {
        GameObject nearestEnemy = FindNearestEnemy();
        if (nearestEnemy != null)
        {
            Vector3 directionToEnemy = (nearestEnemy.transform.position - playerCamera.transform.position).normalized;
            
            // Add some human-like smoothing to make it less obvious
            Vector3 currentDirection = playerCamera.transform.forward;
            Vector3 smoothedDirection = Vector3.Slerp(currentDirection, directionToEnemy, 0.3f);
            
            return smoothedDirection;
        }
        
        return playerCamera.transform.forward;
    }
    
    /// <summary>
    /// Find nearest enemy player
    /// </summary>
    GameObject FindNearestEnemy()
    {
        GameObject nearestEnemy = null;
        float shortestDistance = float.MaxValue;
        
        foreach (GameObject player in allPlayers)
        {
            if (player == playerController.gameObject) continue;
            
            float distance = Vector3.Distance(transform.position, player.transform.position);
            if (distance < shortestDistance && distance <= range)
            {
                shortestDistance = distance;
                nearestEnemy = player;
            }
        }
        
        return nearestEnemy;
    }
    
    /// <summary>
    /// Apply recoil to camera
    /// </summary>
    void ApplyRecoil()
    {
        // Simple recoil - would need to integrate with PlayerController
        Vector2 recoil = new Vector2(Random.Range(-recoilAmount, recoilAmount), Random.Range(-recoilAmount * 0.5f, 0));
        // This would need to be applied to the camera rotation
    }
    
    /// <summary>
    /// Debug keys for toggling weapon cheats
    /// </summary>
    void HandleCheatToggles()
    {
        // Toggle no recoil with F4
        if (Input.GetKeyDown(KeyCode.F4))
        {
            noRecoilEnabled = !noRecoilEnabled;
            Debug.Log($"[CHEAT_DETECTION] No recoil {(noRecoilEnabled ? "ENABLED" : "DISABLED")} by player {playerController.gameObject.name}");
        }
        
        // Toggle no spread with F5
        if (Input.GetKeyDown(KeyCode.F5))
        {
            noSpreadEnabled = !noSpreadEnabled;
            Debug.Log($"[CHEAT_DETECTION] No spread {(noSpreadEnabled ? "ENABLED" : "DISABLED")} by player {playerController.gameObject.name}");
        }
        
        // Toggle rapid fire with F6
        if (Input.GetKeyDown(KeyCode.F6))
        {
            rapidFireEnabled = !rapidFireEnabled;
            Debug.Log($"[CHEAT_DETECTION] Rapid fire {(rapidFireEnabled ? "ENABLED" : "DISABLED")} by player {playerController.gameObject.name}");
        }
        
        // Toggle aimbot with F7
        if (Input.GetKeyDown(KeyCode.F7))
        {
            aimbotEnabled = !aimbotEnabled;
            Debug.Log($"[CHEAT_DETECTION] Aimbot {(aimbotEnabled ? "ENABLED" : "DISABLED")} by player {playerController.gameObject.name}");
        }
    }
    
    /// <summary>
    /// Apply active cheat effects
    /// </summary>
    void ApplyCheatEffects()
    {
        // Sync aimbot state with PlayerController
        if (playerController != null)
        {
            aimbotEnabled = playerController.aimbotEnabled;
        }
    }
    
    /// <summary>
    /// Find all players in the scene
    /// </summary>
    void FindAllPlayers()
    {
        allPlayers = GameObject.FindGameObjectsWithTag("Player");
        Debug.Log($"[CHEAT_DETECTION] Found {allPlayers.Length} players for aimbot targeting");
    }
    
    /// <summary>
    /// Log shot data for ML analysis
    /// </summary>
    void LogShotData(Vector3 direction, RaycastHit hit)
    {
        string logData = $"SHOT_DATA:Player={playerController.gameObject.name},Direction={direction},Hit={hit.collider?.name},Distance={hit.distance},Cheats={GetCheatStatus()}";
        Debug.Log($"[ML_DATA] {logData}");
    }
    
    /// <summary>
    /// Get all active cheat states for ML analysis
    /// </summary>
    public string GetCheatStatus()
    {
        return $"NoRecoil:{noRecoilEnabled},NoSpread:{noSpreadEnabled},RapidFire:{rapidFireEnabled},Aimbot:{aimbotEnabled}";
    }
    
    /// <summary>
    /// Check if any weapon cheats are active
    /// </summary>
    public bool HasActiveCheats()
    {
        return noRecoilEnabled || noSpreadEnabled || rapidFireEnabled || aimbotEnabled;
    }
}
