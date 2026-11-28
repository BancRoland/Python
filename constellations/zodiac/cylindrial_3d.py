import matplotlib.pyplot as plt
import numpy as np
from numpy import sin, cos, pi
import utils
import argparse
import toml
import time
import csv_read_zodiac
from utils import *
from cylindrial import *





def generate_3d(borders: ListOfSkylines, 
                constellation_lines: ListOfSkylines, 
                stars: ListOfSkypoints, 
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
    list_of_separated_constellations = borders.get_a_list_of_separated_constellations()
    # print(list_of_separated_constellations)
    # import time
    # time.sleep(10000)
    # list_of_separated_constellations = ["UMI", "DRA", "CAS"]
    # list_of_separated_constellations = ["DRA", "LMI"]
    # list_of_separated_constellations = ['CAS', 'AND', 'CVN', 'CMI', 'DRA', 'LMI', 'CNC', 'GEM', 'ARI', 'CAM', 'BOO', 'AUR', 'PEG', 'PER', 'CEP', 'COM', 'LAC', 'HER', 'EQU', 'TRI', 'LYN', 'UMI', 'CYG', 'LYR', 'SGE', 'VUL', 'DEL', 'UMA', 'CRB', 'SER1']
    # list_of_separated_constellations = ['LMI', 'CNC', 'GEM', 'ARI', 'CAM', 'BOO']
    # list_of_separated_constellations = ['SER1']
    # list_of_separated_constellations = ['SGE_VUL', 'DEL_EQU']
    # list_of_separated_constellations = ["GEM","SCO","SGR"]
    list_of_separated_constellations = ["AUR", "TAU"]

    list_of_puzzle_pieces: list[OnePieceOfPuzzle] = []


    for constellation in list_of_separated_constellations:


        puzzle_piece = PuzzlePiece(constellation_lines,stars, borders)


        pp = puzzle_piece.get_constellation_pieces(     constellation,
                                                        proj_vals, 
                                                        line_depth_mm, 
                                                        hmg2,
                                                        hmg)




    if GENERATTE_3D:

        # plot_a_list_of_closedDrawing(remover_list_of_drawing)

        list_of_all_line_contours: list[ClosedDrawing] = []
        list_of_all_star_contours: list[ClosedDrawing] = []
           

        eclitic_dots: list[ClosedDrawing]
        eclitic_dots, _ = get_cyl_projection_for_stars(  ecliptic,
                                                            proj_vals=proj_vals, 
                                                            base_thickness_mm=base_thickness_mm,
                                                            hmg2=hmg2, 
                                                            hmg=hmg )

        ecliptic_remover_list = []
        for e in eclitic_dots:
            e.multiply_with_scalar(multiplier)
            ecliptic_poly = Polygon(e.i_want_to_make_polygon())
            ecliptic_poly = ecliptic_poly.buffer(5*clearance)

            ecliptic_remover_element = trimesh.creation.extrude_polygon(ecliptic_poly, height = 0.5*base_thickness_mm/3)
            ecliptic_remover_element.apply_translation([0, 0, 0.5*base_thickness_mm/3])
            ecliptic_remover_list.append(ecliptic_remover_element)
        ecliptic_remover = trimesh.boolean.union(ecliptic_remover_list, engine="manifold")



        

        for piece in list_of_puzzle_pieces:
            list_of_all_line_contours.extend(piece.line_contours)
            list_of_all_star_contours.extend(piece.star_contours)

        line_remover_element_list=[]

        # Generate 3d objects from remover drawings
        for constellation_object in list_of_all_line_contours:

            constellation_object.multiply_with_scalar(multiplier)

            remover_poly = Polygon(constellation_object.i_want_to_make_polygon())
            remover_poly = remover_poly.buffer(5*clearance)


            remover_element = trimesh.creation.extrude_polygon(remover_poly, height = 10*base_thickness_mm)
            # remover_element.apply_translation([0, 0, constellation_object.offset])
            line_remover_element_list.append(remover_element)


        star_remover_element_list=[]

        # Generate 3d objects from remover drawings
        for constellation_object in list_of_all_star_contours:

            constellation_object.multiply_with_scalar(multiplier)

            remover_poly = Polygon(constellation_object.i_want_to_make_polygon())
            remover_poly = remover_poly.buffer(5*clearance)


            star_remover_element = trimesh.creation.extrude_polygon(remover_poly, height = 10*base_thickness_mm)
            # remover_element.apply_translation([0, 0, constellation_object.offset])
            star_remover_element_list.append(star_remover_element)

        star_remover_body = trimesh.boolean.union(star_remover_element_list, engine="manifold")
        star_remover_body.apply_translation([0, 0, -0.1])
        star_remover_body.export(f"remover.stl")

        ultimate_remover = trimesh.boolean.union([*line_remover_element_list,  *star_remover_element_list, ecliptic_remover], engine="manifold")



        # get all the transparent stars

        trans_star_list = []

        for star_object in list_of_all_star_contours:
            # white_object.multiply_with_scalar(multiplier)
            star_poly = Polygon(star_object.i_want_to_make_polygon())
            star_poly = star_poly.buffer(-clearance)
            trans_star = trimesh.creation.extrude_polygon(star_poly, height = 3*base_thickness_mm/3+0.2)

            trans_star_list.append(trans_star)


        # get all the white lines

        white_line_list = []

        for line_object in  list_of_all_line_contours:
            # white_object.multiply_with_scalar(multiplier)
            white_line_poly = Polygon(line_object.i_want_to_make_polygon())
            white_line_poly = white_line_poly.buffer(-clearance)
            white_line = trimesh.creation.extrude_polygon(white_line_poly, height = 2*base_thickness_mm/3+0.1)

            white_line_list.append(white_line)




        



        for piece in list_of_puzzle_pieces:

            border = piece.border

            border.multiply_with_scalar(multiplier)

            base_countour_polygon = Polygon(border.i_want_to_make_polygon())
            base_countour_polygon = base_countour_polygon.buffer(-clearance)
            base_plate = trimesh.creation.extrude_polygon(base_countour_polygon, height = base_thickness_mm/3)

            base_working_area = trimesh.creation.extrude_polygon(base_countour_polygon, height = 10*base_thickness_mm)



            #remove the things

            ultimate_black = trimesh.boolean.difference([base_plate, ultimate_remover], engine="manifold") 

            # ultimate_black = trimesh.boolean.union([ultimate_black], engine="manifold")
            ultimate_black.apply_translation([0, 0, 2*base_thickness_mm/3])

            ultimate_black_stl  = trimesh.boolean.intersection([ultimate_black, base_working_area],     engine="manifold")
            ultimate_black_stl.export(f"{border.name}_black.stl")



            #White

            white_base = piece.border
            w_base_countour_polygon = Polygon(white_base.i_want_to_make_polygon())
            w_base_countour_polygon = base_countour_polygon.buffer(-clearance)
            white_base_plate = trimesh.creation.extrude_polygon(w_base_countour_polygon, height = base_thickness_mm/3)

            ultimate_white = trimesh.boolean.union([*white_line_list, white_base_plate], engine="manifold")
            ultimate_white.apply_translation([0, 0, base_thickness_mm/3])
            ultimate_white = trimesh.boolean.difference([ultimate_white, star_remover_body],engine="manifold")

            ultimate_white_stl  = trimesh.boolean.intersection([ultimate_white, base_working_area],     engine="manifold")
            ultimate_white_stl.export(f"{border.name}_white.stl")
            

            
            #Trans
 
            trans_base = piece.border
            trans_base_countour_polygon = Polygon(trans_base.i_want_to_make_polygon())
            trans_base_countour_polygon = trans_base_countour_polygon.buffer(-clearance)
            trans_base_plate = trimesh.creation.extrude_polygon(w_base_countour_polygon, height = base_thickness_mm/3)
            trans_star_list.append(trans_base_plate)

            ultimate_trans = trimesh.boolean.union(trans_star_list, engine="manifold")
            ultimate_trans.apply_translation([0, 0, +base_thickness_mm/3])


            ultimate_trans_stl  = trimesh.boolean.intersection([ultimate_trans, base_working_area],     engine="manifold")
            ultimate_trans_stl.export(f"{border.name}_trans.stl")
            







