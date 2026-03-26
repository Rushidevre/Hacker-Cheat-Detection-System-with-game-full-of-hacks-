using UnityEngine;

/// <summary>
/// Wallhack visualization system for testing cheat detection
/// Renders enemy positions through walls when enabled
/// </summary>
public class WallhackRenderer : MonoBehaviour
{
    [Header("Wallhack Settings")]
    public bool wallhackEnabled = false;
    public Material wallhackMaterial;
    public float wallhackDistance = 50f;
    public Color enemyColor = Color.red;
    public Color friendlyColor = Color.green;
    
    // Private variables
    private Camera playerCamera;
    private PlayerController playerController;
    private GameObject[] allPlayers;
    private LayerMask wallLayer;
    
    void Start()
    {
        playerCamera = GetComponent<Camera>();
        playerController = GetComponentInParent<PlayerController>();
        
        // Set up wall layer mask
        wallLayer = LayerMask.GetMask("Default", "Wall", "Obstacle");
        
        // Find all players
        FindAllPlayers();
        
        // Create wallhack material if not assigned
        if (wallhackMaterial == null)
        {
            CreateWallhackMaterial();
        }
        
        Debug.Log($"[CHEAT_DETECTION] Wallhack renderer initialized for player {playerController?.gameObject.name}");
    }
    
    void Update()
    {
        // Sync with player controller wallhack state
        if (playerController != null)
        {
            wallhackEnabled = playerController.wallhackEnabled;
        }
        
        if (wallhackEnabled)
        {
            RenderWallhackEffects();
        }
    }
    
    /// <summary>
    /// Render wallhack effects for all players
    /// </summary>
    void RenderWallhackEffects()
    {
        foreach (GameObject player in allPlayers)
        {
            if (player == playerController?.gameObject) continue;
            
            // Check if player is within range
            float distance = Vector3.Distance(transform.position, player.transform.position);
            if (distance > wallhackDistance) continue;
            
            // Check if player is behind wall
            bool isBehindWall = IsPlayerBehindWall(player);
            
            if (isBehindWall)
            {
                // Render wallhack effect
                RenderPlayerThroughWall(player, distance);
                
                // Log wallhack usage for ML detection
                if (Time.frameCount % 60 == 0) // Log once per second
                {
                    LogWallhackUsage(player, distance);
                }
            }
        }
    }
    
    /// <summary>
    /// Check if player is behind a wall
    /// </summary>
    bool IsPlayerBehindWall(GameObject targetPlayer)
    {
        Vector3 targetPosition = targetPlayer.transform.position + Vector3.up; // Aim at chest height
        
        // Raycast from camera to target
        RaycastHit hit;
        if (Physics.Linecast(playerCamera.transform.position, targetPosition, out hit, wallLayer))
        {
            // If we hit something that's not the target player, they're behind a wall
            return hit.collider.gameObject != targetPlayer;
        }
        
        return false;
    }
    
    /// <summary>
    /// Render player through wall using various methods
    /// </summary>
    void RenderPlayerThroughWall(GameObject player, float distance)
    {
        // Method 1: Highlight renderer (simple approach)
        HighlightPlayerRenderer(player, distance);
        
        // Method 2: Draw 3D icon at player position
        DrawPlayerIcon(player, distance);
        
        // Method 3: Show player info on screen
        ShowPlayerInfo(player, distance);
    }
    
    /// <summary>
    /// Highlight player renderer through walls
    /// </summary>
    void HighlightPlayerRenderer(GameObject player, float distance)
    {
        Renderer[] renderers = player.GetComponentsInChildren<Renderer>();
        
        foreach (Renderer renderer in renderers)
        {
            if (renderer == null) continue;
            
            // Create a copy of the material for wallhack rendering
            Material[] materials = renderer.materials;
            
            for (int i = 0; i < materials.Length; i++)
            {
                // Make material visible through walls
                materials[i]..SetInt("_ZWrite", 0);
                materials[i].SetColor("_Color", GetPlayerColor(player));
                materials[i].SetFloat("_Alpha", 0.8f);
            }
            
            renderer.materials = materials;
        }
    }
    
    /// <summary>
    /// Draw 3D icon at player position
    /// </summary>
    void DrawPlayerIcon(GameObject player, float distance)
    {
        Vector3 playerPos = player.transform.position + Vector3.up * 2f; // Above head
        
        // Draw a simple cube or sphere at player position
        Gizmos.color = GetPlayerColor(player);
        Gizmos.DrawWireSphere(playerPos, 0.5f);
        
        // This would be better with actual GameObject rendering in a real implementation
    }
    
    /// <summary>
    /// Show player information on screen
    /// </summary>
    void ShowPlayerInfo(GameObject player, float distance)
    {
        // Convert world position to screen position
        Vector3 screenPos = playerCamera.WorldToScreenPoint(player.transform.position + Vector3.up);
        
        // Only show if in front of camera
        if (screenPos.z > 0)
        {
            // This would typically use GUI or UI system
            // For now, we'll just log it
            string playerInfo = $"{player.name} - {distance:F1}m";
            
            // In a real implementation, you'd draw this on screen
            Debug.Log($"[WALLHACK_UI] {playerInfo} at screen position ({screenPos.x:F0}, {screenPos.y:F0})");
        }
    }
    
    /// <summary>
    /// Get color for player (enemy vs friendly)
    /// </summary>
    Color GetPlayerColor(GameObject player)
    {
        // Simple logic: all other players are enemies
        // In a team-based game, you'd check teams here
        return enemyColor;
    }
    
    /// <summary>
    /// Create wallhack material
    /// </summary>
    void CreateWallhackMaterial()
    {
        wallhackMaterial = new Material(Shader.Find("Standard"));
        wallhackMaterial.SetFloat("_Mode", 3); // Transparent mode
        wallhackMaterial.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
        wallhackMaterial.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        wallhackMaterial.SetInt("_ZWrite", 0);
        wallhackMaterial.DisableKeyword("_ALPHATEST_ON");
        wallhackMaterial.EnableKeyword("_ALPHABLEND_ON");
        wallhackMaterial.DisableKeyword("_ALPHAPREMULTIPLY_ON");
        wallhackMaterial.renderQueue = 3000;
    }
    
    /// <summary>
    /// Find all players in the scene
    /// </summary>
    void FindAllPlayers()
    {
        allPlayers = GameObject.FindGameObjectsWithTag("Player");
        Debug.Log($"[WALLHACK] Found {allPlayers.Length} players for wallhack rendering");
    }
    
    /// <summary>
    /// Log wallhack usage for ML detection
    /// </summary>
    void LogWallhackUsage(GameObject targetPlayer, float distance)
    {
        Vector3 targetDirection = (targetPlayer.transform.position - transform.position).normalized;
        float angleToTarget = Vector3.Angle(playerCamera.transform.forward, targetDirection);
        
        string logData = $"WALLHACK_USAGE:Player={playerController?.gameObject.name},Target={targetPlayer.name},Distance={distance:F1},Angle={angleToTarget:F1},Time={Time.time:F2}";
        Debug.Log($"[ML_DATA] {logData}");
        
        // Additional suspicious behavior detection
        if (angleToTarget > 90f)
        {
            Debug.Log($"[CHEAT_DETECTION] Suspicious: Player looking away from wallhacked target at {angleToTarget:F1} degrees");
        }
    }
    
    /// <summary>
    /// Toggle wallhack (called from PlayerController)
    /// </summary>
    public void ToggleWallhack(bool enabled)
    {
        wallhackEnabled = enabled;
        
        if (enabled)
        {
            Debug.Log($"[CHEAT_DETECTION] Wallhack ENABLED for player {playerController?.gameObject.name}");
        }
        else
        {
            Debug.Log($"[CHEAT_DETECTION] Wallhack DISABLED for player {playerController?.gameObject.name}");
        }
    }
    
    /// <summary>
    /// Check if wallhack is currently active
    /// </summary>
    public bool IsWallhackActive()
    {
        return wallhackEnabled;
    }
    
    void OnDrawGizmos()
    {
        if (wallhackEnabled && playerCamera != null)
        {
            // Draw wallhack range
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, wallhackDistance);
            
            // Draw lines to wallhacked players
            if (allPlayers != null)
            {
                foreach (GameObject player in allPlayers)
                {
                    if (player == playerController?.gameObject) continue;
                    
                    float distance = Vector3.Distance(transform.position, player.transform.position);
                    if (distance <= wallhackDistance && IsPlayerBehindWall(player))
                    {
                        Gizmos.color = GetPlayerColor(player);
                        Gizmos.DrawLine(playerCamera.transform.position, player.transform.position + Vector3.up);
                    }
                }
            }
        }
    }
}
