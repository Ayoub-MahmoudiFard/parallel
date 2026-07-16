jQuery(document).ready(function() {

    jQuery('#method').change(function() {

        var mt = jQuery(this).val();

        if( mt ) {

            jQuery.ajax({
                url: "/methods/"+mt,
                method: "GET",
                dataType: "json",

                success: function(response) {
                    
                    var select = jQuery("#tools");
                    select.empty();
                    select.append('<option value="">__انتخاب ابزار__</option>');

                    // افزودن گزینه‌ها
                    response.forEach(function(item) {
                        select.append(
                            '<option value="' + item.id + '">' + item.name + '</option>'
                        );
                    });
                },

                error: function(xhr, status, error) {
                    console.error("خطا در دریافت داده:", error);
                }
            });

        }
        else {
            jQuery('#tools').html('<option value="">__انتخاب ابزار__</option>');
        }

    });

    jQuery('#run-algoritm').click(function() {
        
        let method = jQuery('#method').val();
        let tools = jQuery('#tools').val();
        let scenario = jQuery('#scenario').val();

        jQuery('#method-name').html(method);
        jQuery('#tools-name').html(tools);

        var senario_document = jQuery("#result-document");
        var execute_result = jQuery("#execute-result");

        if( method == '' || tools == ''  ) {
            jQuery('#alertMSG').html(' <p class="alert alert-warning">لطفاً فرم را تکمیل نماید!</p> ');
        }
        else {

            senario_document.empty();

            jQuery('#senario-modal-btn').click();
            
            senario_document.html('<img src="/static/img/loading.gif" width="200" /> <h4 class="loading"> درحال انجام محاسبات ...</h4>');
            jQuery('#execute-time').html('');
            jQuery('#cenario-name').html('');
            jQuery("#execute-result").html('');

            let create_url = '/'+method+'/'+tools+'/'+scenario;
            
            jQuery.ajax({
                url: create_url,
                method: "GET",
                dataType: "json",

                success: function(response) {

                    senario_document.empty();

                    if( response['senario_name'] ) {

                        jQuery('#execute-time').html(response['execution_time'].toFixed(2));
                        jQuery('#cenario-name').html(response['senario_name']);

                        execute_result.empty();
                        execute_result.append('<b>Primary Output:</b>\n');

                        response['output'].forEach(function(item) {
                            execute_result.append(
                                '<div>'+item+'</div>'
                            );
                        });

                        senario_document.html(response['document'].body);

                    }
                    else {
                        senario_document.append('<p class="alert alert-danger">خطا در اجرای سناریو رخ داده است!</p>');
                    }

                },

                error: function(xhr, status, error) {
                    console.error("خطا در دریافت داده:", error);
                }
            });
        }

    });

});