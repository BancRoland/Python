from utils import *


def get_adder__body(list_of_all_contours: list[ClosedDrawing],
                    extrude_height,
                    clearance):
    my_list = []

    for object in list_of_all_contours:
        # white_object.multiply_with_scalar(multiplier)
        poly = Polygon(object.i_want_to_make_polygon())
        poly = poly.buffer(-clearance)
        positive__body = trimesh.creation.extrude_polygon(poly, height = extrude_height)

        my_list.append(positive__body)

    positive__body = trimesh.boolean.union(my_list, engine="manifold")

    return positive__body


def get_remover__body_list(list_of_all_contours: list[ClosedDrawing],
                           scale_multilier: float,
                           clearance: float,
                           base_thickness_mm: float):
    remover__body_list=[]

    for contours in list_of_all_contours:

        contours.multiply_with_scalar(scale_multilier)

        countour__body = Polygon(contours.i_want_to_make_polygon())
        countour__body = countour__body.buffer(5*clearance)


        remover__body_element = trimesh.creation.extrude_polygon(countour__body, height = 10*base_thickness_mm)

        remover__body_list.append(remover__body_element)
    
    remover__body = trimesh.boolean.union(remover__body_list, engine="manifold")

    return remover__body





def get_ecliptic_lines(eclitic_dots: list[ClosedDrawing],
                       scale_multiplier: float,
                       clearance: float,
                       base_thickness_mm: float,
                       projection: ProjType):  

    if projection is ProjType.Cylindrical:
        shiftlist = [-2*np.pi,0,2*np.pi]
    elif projection is ProjType.Stereographic:
        shiftlist = [0]
    else:
        raise ValueError("")

    ecliptical_line__remover_list = []  # 
    for e in eclitic_dots:

        for shiftval in shiftlist:
            piece_copied = copy.deepcopy(e)
            piece_copied.multiply_with_scalar(scale_multiplier)

            piece_shifted = piece_copied.shift_points(shifting_vector = Vector(x= 0, y= shiftval*scale_multiplier, z=0))

            ecliptic_line__poly = Polygon(piece_shifted.i_want_to_make_polygon())
            ecliptic_line__poly = ecliptic_line__poly.buffer(5*clearance)

            ecliptic_line__body = trimesh.creation.extrude_polygon(ecliptic_line__poly, height = 0.6*base_thickness_mm/3)
            ecliptic_line__body.apply_translation([0, 0, 2.5*base_thickness_mm/3])
            ecliptical_line__remover_list.append(ecliptic_line__body)

    ecliptic_remover__body = trimesh.boolean.union(ecliptical_line__remover_list, engine="manifold")
    return ecliptic_remover__body


def get_all_stars_and_lines(list_of_puzzle_pieces: list[OnePieceOfPuzzle],
                            scale_multiplier: float,
                            projection: ProjType):
    """
    gives back the contours from stars and lines for a list of pieces
    """
    # EVERYTHING IS ALREADY DONE HERE

    list_of_all_star_contours: list[ClosedDrawing] = []
    list_of_all_line_contours: list[ClosedDrawing] = []

    if projection is ProjType.Cylindrical:
        # all stars should be repeated outside the borders for the cylindrical projecton
        # this is only an esthetical thing. onyl the stars, not the lines
        for piece in list_of_puzzle_pieces:

            # shift on left, one middle, one right
            for shiftval in [-2*np.pi,0,2*np.pi]:
                piece_copied    = copy.deepcopy(piece)
                piece_shifted   = piece_copied.shift_points(shifting_vector = Vector(x= 0, y= shiftval*scale_multiplier, z=0))

                list_of_all_star_contours.extend(piece_shifted.star_contours)

                if shiftval == 0:
                    list_of_all_line_contours.extend(piece_shifted.line_contours)
        
        return list_of_all_star_contours, list_of_all_line_contours

    elif projection is ProjType.Stereographic:
        for piece in list_of_puzzle_pieces:
            list_of_all_star_contours.extend(piece.star_contours)
            list_of_all_line_contours.extend(piece.line_contours)
        
        return list_of_all_star_contours, list_of_all_line_contours

    else:
        raise ValueError("")


from utils_cylindrial import *

def extract_puzzle_piece_object(constellation, 
                                constellation_line_list, 
                                constellation_stars_list, 
                                constellation_borders_list,
                                proj_vals,
                                line_depth_mm,
                                base_thickness_mm,
                                hmg2,
                                hmg,
                                star_multiplier: float,
                                projection: ProjType,
                                stripe_width: float = None,
                                segmentation_flag = False
                                )-> OnePieceOfPuzzle:

    constellation_puzzle_piece = OnePieceOfPuzzle(border=ClosedDrawing([]), 
                                                  line_skeleton= ListOfLines(list_of_lines=[]),
                                                  line_contours=[],
                                                  star_points=ListOfVectors(list_of_vector=[]),
                                                  star_contours=[], 
                                                  name = constellation)


    # for constellation_line in constellation_line_list:
    constellation_puzzle_piece.line_contours, constellation_puzzle_piece.line_skeleton = get_projection_for_constellation_line_contours(constellation_line_list, 
                                                                                proj_vals, 
                                                                                stripe_width=stripe_width, 
                                                                                thickness= line_depth_mm*2, 
                                                                                offset=0,
                                                                                segmentation_flag = segmentation_flag,
                                                                                projection = projection)

        
    
    constellation_puzzle_piece.star_contours, constellation_puzzle_piece.star_points = get_projection_for_stars(stars_of_constellation=constellation_stars_list, 
                                                                                                                proj_vals = proj_vals, 
                                                                                                                base_thickness_mm = base_thickness_mm, 
                                                                                                                hmg2 = hmg2, 
                                                                                                                hmg = hmg, 
                                                                                                                star_multiplier = star_multiplier,
                                                                                                                projection = projection,
                                                                                                                segmentation_flag = segmentation_flag)


        # remover_list_of_drawing.extend(get_projection_for_star(star, proj_vals, radius=rad, thickness= base_thickness_mm*3, offset=-base_thickness_mm))

    constellation_puzzle_piece.border = get_projection_for_list_of_lines(   constellation_borders_list,
                                                                            proj_vals=proj_vals, 
                                                                            thickness=base_thickness_mm,
                                                                            offset=0,
                                                                            projection = projection,
                                                                            segmentation_flag = segmentation_flag)

    return constellation_puzzle_piece




def get_puzzle_piece(   constellation,
                            all_constellation_lines: ListOfSkylines,
                            all_star_places: ListOfSkypoints,
                            all_border_lines: ListOfSkylines,
                            proj_vals: ProjVals,
                            line_depth_mm: float,
                            base_thickness_mm: float,
                            hmg2: float,
                            hmg: float,
                            star_multiplier: float,
                            stripe_width: float,
                            projection: ProjType
                            ) -> OnePieceOfPuzzle :

    # Get the stripes of constellation_lines
    constellation_line_list: ListOfSkylines = all_constellation_lines.get_only_the_lines_realted_to_this_constellation(constellation)

    # Get the holes of stars
    constellation_stars_list: ListOfSkypoints = all_star_places.get_only_the_stars_from_this_constellation(constellation)

    #Get the base contour
    constellation_borders_list: ListOfSkylines = all_border_lines.get_only_the_lines_realted_to_this_constellation(constellation)

    print(len(constellation_line_list.list_of_skylines))
    print(len(constellation_stars_list.list_of_skypoints))
    print(len(constellation_borders_list.list_of_skylines))


    if projection is ProjType.Cylindrical:
        constellation_puzzle_piece = extract_puzzle_piece_object(   constellation = constellation, 
                                                                        constellation_line_list = constellation_line_list, 
                                                                        constellation_stars_list = constellation_stars_list, 
                                                                        constellation_borders_list = constellation_borders_list,
                                                                        proj_vals = proj_vals,
                                                                        line_depth_mm = line_depth_mm,
                                                                        base_thickness_mm = base_thickness_mm,
                                                                        hmg2 = hmg2,
                                                                        hmg = hmg,
                                                                        star_multiplier = star_multiplier,
                                                                        projection = projection,
                                                                        stripe_width=stripe_width,
                                                                        segmentation_flag = False
                                                                        )





        if constellation_puzzle_piece.is_this_piece_segmented():
            constellation_puzzle_piece = extract_puzzle_piece_object(   constellation, 
                                                                                constellation_line_list, 
                                                                                constellation_stars_list, 
                                                                                constellation_borders_list,
                                                                                proj_vals,
                                                                                line_depth_mm,
                                                                                base_thickness_mm,
                                                                                hmg2,
                                                                                hmg,
                                                                                stripe_width=stripe_width,
                                                                                segmentation_flag = True
                                                                                )

        return constellation_puzzle_piece

    elif(projection is ProjType.Stereographic):
        constellation_puzzle_piece = extract_puzzle_piece_object(   constellation, 
                                                                    constellation_line_list, 
                                                                    constellation_stars_list, 
                                                                    constellation_borders_list,
                                                                    proj_vals,
                                                                    line_depth_mm,
                                                                    base_thickness_mm,
                                                                    hmg2,
                                                                    hmg,
                                                                    stripe_width=stripe_width,
                                                                    star_multiplier=star_multiplier,
                                                                    projection=ProjType.Stereographic,
                                                                    segmentation_flag = False
                                                                    )


        return constellation_puzzle_piece
    
    else:
        raise ValueError("projection type is None")
