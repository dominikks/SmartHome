#pragma once

#include <stdint.h>

// Crisp 7x7 monochrome pixel-art icons for the 64x32 RGB LED Matrix.
// Each byte encodes one row in the upper 7 bits (bit 7 = leftmost pixel, bit 1 = rightmost).

// Sun icon (PV production)
static const uint8_t ICON_SUN[7] = {
    0b00010000,  // ...*...
    0b10111010,  // *.***.*
    0b01111100,  // .*****.
    0b11111110,  // *******
    0b01111100,  // .*****.
    0b10111010,  // *.***.*
    0b00010000,  // ...*...
};

// House icon (Home consumption)
static const uint8_t ICON_HOUSE[7] = {
    0b00010000,  // ...*...
    0b00111000,  // ..***..
    0b01111100,  // .*****.
    0b11111110,  // *******
    0b01101100,  // .**.**.
    0b01101100,  // .**.**.
    0b01111100,  // .*****.
};

// Server rack icon (Server / homelab consumption)
static const uint8_t ICON_SERVER[7] = {
    0b11111110,  // *******
    0b10111010,  // *.***.*
    0b11111110,  // *******
    0b00000000,  // .......
    0b11111110,  // *******
    0b10111010,  // *.***.*
    0b11111110,  // *******
};

// Grid pylon icon (Neutral / balanced)
static const uint8_t ICON_GRID[7] = {
    0b00010000,  // ...*...
    0b11111110,  // *******
    0b00111000,  // ..***..
    0b01111100,  // .*****.
    0b00101000,  // ..*.*..
    0b01010100,  // .*.*.*.
    0b10000010,  // *.....*
};

// Right-pointing arrow (Exporting / feeding into grid)
static const uint8_t ICON_GRID_EXPORT[7] = {
    0b00010000,  // ...*...
    0b00011000,  // ...**..
    0b11111100,  // ******.
    0b11111110,  // *******
    0b11111100,  // ******.
    0b00011000,  // ...**..
    0b00010000,  // ...*...
};

// Left-pointing arrow (Importing / drawing from grid)
static const uint8_t ICON_GRID_IMPORT[7] = {
    0b00010000,  // ...*...
    0b00110000,  // ..**...
    0b01111110,  // .******
    0b11111110,  // *******
    0b01111110,  // .******
    0b00110000,  // ..**...
    0b00010000,  // ...*...
};
