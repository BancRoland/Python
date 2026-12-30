import matplotlib.pyplot as plt
import numpy as np
from numpy import sin, cos, pi
import utils
import argparse
import toml
import time
import csv_read_zodiac
from utils import *
import copy
from utils_cylindrial import *
from utils_3d import *


scale_multiplier = 103.27*69.5/71.6*0.6

star_multiplier = 2
stripe_width=0.01

base_thickness_mm = 1
SAVE_EACH_PIECE_PNG = False
GENERATTE_3D = True



def print_cyl(constellations_for_borders_list, 
              center_Dec_deg, 
              root, 
              center_ra_deg, 
              zrot_deg, 
              constellation_line_list,
              constellations_for_stars_list,
              hmg,
              hmg2,
              a,
              DPI):

    x_realm = [-3.3, 4]
    y_realm = [-1.8, 1.5]
    x_span = abs(x_realm[0]-x_realm[1])
    y_span = abs(y_realm[0]-y_realm[1])
    x_y_scale=x_span/y_span
    base_scale=5

    plt.figure(figsize=(x_y_scale*base_scale, base_scale))

    if 1:
        # print()
        # print(constellations_for_borders_list)
        used_borders_list = []
        for idx,constellation_for_borders in enumerate(constellations_for_borders_list):
            print(f"Borders\t{idx} len: {len(constellations_for_borders_list)}\t{constellation_for_borders}")
            data_file_path=f"{root}/constellations/prev/borders/{constellation_for_borders}.csv"

            borders = csv_read_zodiac.read_lines_csv(data_file_path)
            # print("B")

            proj_vals=utils.ProjVals(center_Dec_deg,center_ra_deg,zrot_deg)
            utils.plot_cylindrical_borders(borders, proj_vals, used_borders_list)
            # print(used_borders_list)
            # print("A")

    if 1:
        for idx,constellation_for_line in enumerate(constellation_line_list):
            print(f"lines\t{idx} len: {len(constellation_line_list)}")
            data_file_path = f"{root}/constellations/prev/{constellation_for_line}.csv"

            data = csv_read_zodiac.read_lines_csv(data_file_path)
            utils.plot_cylindrical_lines(data, proj_vals, Break_line=0.1)


    if 1:
        DATA=[]
        for idx, constellation_for_stars in enumerate(constellations_for_stars_list):
            print(f"stars\t{idx} len: {len(constellations_for_stars_list)}")
            data_file_path=f"{root}/constellations/prev/{constellation_for_stars}.csv"

            data = csv_read_zodiac.read_stars_csv(data_file_path)
            DATA.append(data)
        utils.plot_cylindrical_stars(DATA, proj_vals,hmg,hmg2,a)


    if 1:
        DATA=[]

        data_file_path=f"{root}/constellations/prev/ecliptic.csv"
        data = csv_read_zodiac.read_stars_csv(data_file_path)
        DATA.append(data)
        utils.plot_cylindrical_ecliptic(DATA,proj_vals,hmg,hmg2,a)

        DATA=[]

        data_file_path=f"{root}/constellations/prev/eqinox.csv"
        data = csv_read_zodiac.read_stars_csv(data_file_path)
        DATA.append(data)
        utils.plot_cylindrical_equinox(DATA,proj_vals,hmg,hmg2,a)


    # plt.xlim([0*np.pi,2.25*np.pi])

    # plt.ylim([-np.pi/2,np.pi/2])

    # for i in range(-6,6):
    #     plt.axvline(i/6*np.pi,linestyle="--",color="gray",linewidth=0.5)
    # for i in range(-3,3):
    #     plt.axhline(i/6*np.pi,linestyle="--",color="gray",linewidth=0.5)

    plt.gca().set_aspect('equal', adjustable='box')
 
    plt.xlim(x_realm)
    plt.ylim(y_realm)
    plt.tight_layout(pad=0)
    plt.axis('off')
    plt.margins(0)
    
    # plt.savefig("cylindrical.pdf", dpi=DPI)
    plt.savefig("cylindrical.pdf", dpi=DPI, bbox_inches='tight', pad_inches=0)

    # plt.show()




def generate_3d(all_border_lines: ListOfSkylines, 
                all_constellation_lines: ListOfSkylines, 
                all_star_places: ListOfSkypoints, 
                ecliptic: ListOfSkypoints,
                equinox: ListOfSkypoints,
                proj_vals: ProjVals, 
                hmg,
                hmg2):



    clearance = 0.02
    base_thickness_mm = 3
    line_depth_mm = 0.1
    stripe_width = 0.001

    # borders.print_points()
    list_of_separated_constellations = all_border_lines.get_a_list_of_separated_constellations()
    # print(list_of_separated_constellations)
    # import time
    # time.sleep(10000)
    # list_of_separated_constellations = ["UMI", "DRA", "CAS"]
    # list_of_separated_constellations = ["DRA", "LMI"]
    # list_of_separated_constellations = ['CAS', 'AND', 'CVN', 'CMI', 'DRA', 'LMI', 'CNC', 'GEM', 'ARI', 'CAM', 'BOO', 'AUR', 'PEG', 'PER', 'CEP', 'COM', 'LAC', 'HER', 'EQU', 'TRI', 'LYN', 'UMI', 'CYG', 'LYR', 'SGE', 'VUL', 'DEL', 'UMA', 'CRB', 'SER1']
    # list_of_separated_constellations = ['LMI', 'CNC', 'GEM', 'ARI', 'CAM', 'BOO']
    # list_of_separated_constellations = ['SER1']
    # list_of_separated_constellations = ['SGE_VUL', 'DEL_EQU']
    list_of_separated_constellations = ["GEM","SCO","SGR"]
    # list_of_separated_constellations = ["AUR", "TAU"]





    # combined_star_body = generate_stars_str_grph_3d(stars, proj_vals, hmg, hmg2, clearance, base_thickness_mm, radius=0.004, multiplier=multiplier)



    list_of_puzzle_pieces: list[OnePieceOfPuzzle] = []

    for constellation in list_of_separated_constellations:
        # remover_list_of_drawing: list[ClosedDrawing] = []

        puzzle_piece = get_puzzle_piece(constellation = constellation,
                                        all_constellation_lines = all_constellation_lines,
                                        all_star_places = all_star_places,
                                        all_border_lines = all_border_lines,
                                        proj_vals = proj_vals,
                                        line_depth_mm = line_depth_mm,
                                        base_thickness_mm = base_thickness_mm,
                                        hmg2 = hmg2,
                                        hmg = hmg,
                                        star_multiplier = star_multiplier,
                                        stripe_width = stripe_width,
                                        projection = ProjType.Cylindrical)

        list_of_puzzle_pieces.append(puzzle_piece)








        if SAVE_EACH_PIECE_PNG:
            puzzle_piece.plot_my_drawing(save=True, dest = f"pieces/{constellation}.png")
            # print(constellation)

    if GENERATTE_3D:

        # plot_a_list_of_closedDrawing(remover_list_of_drawing)


        # ECLIPTIC LINES 
        eclitic_dots, _ = get_projection_for_stars( stars_of_constellation=ecliptic,
                                                        proj_vals = proj_vals, 
                                                        base_thickness_mm = base_thickness_mm,
                                                        hmg2 = hmg2, 
                                                        hmg = hmg,
                                                        projection = ProjType.Cylindrical,
                                                        star_multiplier=star_multiplier )

        ecliptic_remover__body = get_ecliptic_lines(eclitic_dots = eclitic_dots,
                                                    scale_multiplier = scale_multiplier,
                                                    clearance = clearance,
                                                    base_thickness_mm = base_thickness_mm,
                                                    projection = ProjType.Cylindrical)

        print(f"ecliptic body generated")

    
        # contours for remover, and adder bodies
        list_of_all_star_contours, list_of_all_line_contours = get_all_stars_and_lines( list_of_puzzle_pieces = list_of_puzzle_pieces,
                                                                                        scale_multiplier = scale_multiplier,
                                                                                        projection = ProjType.Cylindrical)

        print(f"All stars an lines body generated")

  
        star_remover__body = get_remover__body_list(list_of_all_star_contours,
                                                    scale_multiplier, 
                                                    clearance,
                                                    base_thickness_mm)
        
        line_remover__body = get_remover__body_list(list_of_all_line_contours,
                                                    scale_multiplier, 
                                                    clearance,
                                                    base_thickness_mm)

        ultimate_remover__body = trimesh.boolean.union([line_remover__body,  star_remover__body, ecliptic_remover__body], engine="manifold")
        ultimate_remover__body.export(f"ultimate_remover.stl")
        print(f"remover body generated")

            
        star_adder__body = get_adder__body(list_of_all_star_contours, 
                                           extrude_height = 3*base_thickness_mm/3 + (3-1)*0.1,
                                           clearance = clearance)
        
        line_adder__body = get_adder__body(list_of_all_line_contours, 
                                           extrude_height = 2*base_thickness_mm/3 + (2-1)*0.1,
                                           clearance = clearance)

        print(f"Adder body generated")

 
        def get_background():
            BACKGROUND_VERTICAL_SIZE = 2
            BACKGROUND_HORIZONTAL_SIZE = pi+0.5
            background = OnePieceOfPuzzle(border = ClosedDrawing([Vector(-BACKGROUND_VERTICAL_SIZE,BACKGROUND_HORIZONTAL_SIZE,0), 
                                                                Vector(BACKGROUND_VERTICAL_SIZE,BACKGROUND_HORIZONTAL_SIZE,0), 
                                                                Vector(BACKGROUND_VERTICAL_SIZE, -BACKGROUND_HORIZONTAL_SIZE, 0), 
                                                                Vector(-BACKGROUND_VERTICAL_SIZE, -BACKGROUND_HORIZONTAL_SIZE, 0)]),
                                        name="background")
            return background
        background = get_background()

        print(f"background generted")


        for piece in (background, *list_of_puzzle_pieces):

            print(f"Now generating:\t{piece.name}")


            layer_contour__polygon = get_layer_polygon(piece, scale_multiplier, clearance)


            # this will be the cutout. 
            # everything needs to be generated first, then make the intersection.
            # this way the adjacent contellation lines will be visible on the actual piece.
            base_working_area = trimesh.creation.extrude_polygon(layer_contour__polygon, height = 10*base_thickness_mm)




            # BLACK

            black__body = get_body(layer_contour__polygon, 
                                   height           = base_thickness_mm/3, 
                                   union_list       = [], 
                                   translation_val  = 2*base_thickness_mm/3)

            black_subtracted_body       = trimesh.boolean.difference([black__body, ultimate_remover__body], engine="manifold") 
            
            black_intersected__body     = trimesh.boolean.intersection([black_subtracted_body, base_working_area],     engine="manifold")
            black_intersected__body.export(f"{piece.name}_black.stl")

            print("\t-black layer done")



            # WHITE

            white__body = get_body(layer_contour__polygon, 
                                   height           = base_thickness_mm/3, 
                                   union_list       = [line_adder__body], 
                                   translation_val  = 1*base_thickness_mm/3)

            white_subtracted__body      = trimesh.boolean.difference([white__body, star_remover__body],engine="manifold")
            
            white_intersected__body     = trimesh.boolean.intersection([white_subtracted__body, base_working_area],     engine="manifold")
            white_intersected__body.export(f"{piece.name}_white.stl")

            print("\t-white layer done")
            

            
            # TRANSPARENT

            trans__body = get_body(layer_contour__polygon, 
                                   height           = base_thickness_mm/3, 
                                   union_list       = [star_adder__body], 
                                   translation_val  = 0*base_thickness_mm/3)

            trans_subtracted__body      = trans__body

            trans_intersected__body     = trimesh.boolean.intersection([trans_subtracted__body, base_working_area],     engine="manifold")
            trans_intersected__body.export(f"{piece.name}_trans.stl")

            print("\t-trans layer done")

