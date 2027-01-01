package com.godcarcass.desktop;

import com.badlogic.gdx.backends.lwjgl3.Lwjgl3Application;
import com.badlogic.gdx.backends.lwjgl3.Lwjgl3ApplicationConfiguration;
import com.godcarcass.Godcarcass;
import com.godcarcass.Monkey;
import com.godcarcass.Tour;

/** For working on the game: ./gradlew :desktop:run, or --args="--tour 1080x2340" to photograph every screen,
 * or --args="--monkey 320x640 1 20" to mash at random (seed, minutes of game time). */
public class DesktopLauncher {
    public static void main(String[] args) {
        Lwjgl3ApplicationConfiguration c = new Lwjgl3ApplicationConfiguration();
        c.setTitle("Godcarcass");
        String size = args.length > 1 ? args[1] : args.length == 1 && args[0].contains("x") ? args[0] : "540x1140";
        String[] q = size.split("x");
        c.setWindowedMode(Integer.parseInt(q[0]), Integer.parseInt(q[1]));
        c.setForegroundFPS(60);
        boolean tour = args.length > 0 && args[0].equals("--tour");
        boolean monkey = args.length > 0 && args[0].equals("--monkey");
        if (tour || monkey) c.disableAudio(true);
        new Lwjgl3Application(tour ? new Tour(size) : monkey ? new Monkey(Long.parseLong(args[2]), Integer.parseInt(args[3])) : new Godcarcass(), c);
    }
}
