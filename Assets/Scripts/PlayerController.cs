using UnityEngine;

/// <summary>
/// Simple player controller for movement and basic FPS controls
/// Designed for ML security research - includes detectable cheat behaviors
/// </summary>
public class PlayerController : MonoBehaviour
{
    [Header("Movement Settings")]
    public float moveSpeed = 5f;
    public float mouseSensitivity = 2f;
    public float jumpForce = 5f;
    
    [Header("Cheat Detection Flags")]
    public bool speedHackEnabled = false;
    public bool aimbotEnabled = false;
    public bool wallhackEnabled = false;
    
    // Private variables
    private CharacterController controller;
    private Camera playerCamera;
    private float verticalRotation = 0f;
    private Vector3 moveDirection;
    private bool isGrounded;
    
    // Speed hack tracking
    private float normalSpeed;
    private float speedHackMultiplier = 2.5f;
    
    void Start()
    {
        controller = GetComponent<CharacterController>();
        playerCamera = GetComponentInChildren<Camera>();
        normalSpeed = moveSpeed;
        
        // Lock cursor for FPS controls
        Cursor.lockState = CursorLockMode.Locked;
        Cursor.visible = false;
        
        // Initialize cheat detection logging
        Debug.Log($"[CHEAT_DETECTION] Player {gameObject.name} initialized at position {transform.position}");
    }
    
    void Update()
    {
        HandleMovement();
        HandleMouseLook();
        HandleCheatToggles();
        ApplyCheatEffects();
    }
    
    /// <summary>
    /// Handles basic WASD movement
    /// </summary>
    void HandleMovement()
    {
        // Get input
        float horizontal = Input.GetAxis("Horizontal");
        float vertical = Input.GetAxis("Vertical");
        
        // Calculate movement direction
        moveDirection = new Vector3(horizontal, 0, vertical);
        moveDirection = transform.TransformDirection(moveDirection);
        
        // Apply speed (may be modified by cheats)
        float currentSpeed = moveSpeed;
        if (speedHackEnabled)
        {
            currentSpeed *= speedHackMultiplier;
            Debug.Log($"[CHEAT_DETECTION] Speed hack active - speed multiplied by {speedHackMultiplier}");
        }
        
        moveDirection *= currentSpeed;
        
        // Handle jumping
        if (Input.GetButtonDown("Jump") && isGrounded)
        {
            moveDirection.y = jumpForce;
        }
        
        // Apply gravity
        if (!isGrounded)
        {
            moveDirection.y += Physics.gravity.y * Time.deltaTime;
        }
        
        // Move the player
        controller.Move(moveDirection * Time.deltaTime);
        
        // Check if grounded
        isGrounded = controller.isGrounded;
    }
    
    /// <summary>
    /// Handles mouse look for FPS camera controls
    /// </summary>
    void HandleMouseLook()
    {
        float mouseX = Input.GetAxis("Mouse X") * mouseSensitivity;
        float mouseY = Input.GetAxis("Mouse Y") * mouseSensitivity;
        
        // Rotate player horizontally
        transform.Rotate(0, mouseX, 0);
        
        // Rotate camera vertically
        verticalRotation -= mouseY;
        verticalRotation = Mathf.Clamp(verticalRotation, -90f, 90f);
        playerCamera.transform.localRotation = Quaternion.Euler(verticalRotation, 0, 0);
    }
    
    /// <summary>
    /// Debug keys for toggling cheats (for testing detection systems)
    /// </summary>
    void HandleCheatToggles()
    {
        // Toggle speed hack with F1
        if (Input.GetKeyDown(KeyCode.F1))
        {
            speedHackEnabled = !speedHackEnabled;
            Debug.Log($"[CHEAT_DETECTION] Speed hack {(speedHackEnabled ? "ENABLED" : "DISABLED")} by player {gameObject.name}");
        }
        
        // Toggle aimbot with F2
        if (Input.GetKeyDown(KeyCode.F2))
        {
            aimbotEnabled = !aimbotEnabled;
            Debug.Log($"[CHEAT_DETECTION] Aimbot {(aimbotEnabled ? "ENABLED" : "DISABLED")} by player {gameObject.name}");
        }
        
        // Toggle wallhack with F3
        if (Input.GetKeyDown(KeyCode.F3))
        {
            wallhackEnabled = !wallhackEnabled;
            Debug.Log($"[CHEAT_DETECTION] Wallhack {(wallhackEnabled ? "ENABLED" : "DISABLED")} by player {gameObject.name}");
        }
    }
    
    /// <summary>
    /// Applies active cheat effects
    /// </summary>
    void ApplyCheatEffects()
    {
        // Speed hack is applied in HandleMovement()
        
        // Aimbot effect would be handled in Weapon script
        // Wallhack effect would be handled in a separate renderer script
    }
    
    /// <summary>
    /// Get current movement speed for detection analysis
    /// </summary>
    public float GetCurrentSpeed()
    {
        return moveSpeed * (speedHackEnabled ? speedHackMultiplier : 1f);
    }
    
    /// <summary>
    /// Check if any cheats are currently active
    /// </summary>
    public bool HasActiveCheats()
    {
        return speedHackEnabled || aimbotEnabled || wallhackEnabled;
    }
    
    /// <summary>
    /// Get all active cheat states for ML analysis
    /// </summary>
    public string GetCheatStatus()
    {
        return $"SpeedHack:{speedHackEnabled},Aimbot:{aimbotEnabled},Wallhack:{wallhackEnabled}";
    }
}
